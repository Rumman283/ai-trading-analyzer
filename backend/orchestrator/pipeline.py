import time
import traceback
import sys
import os

# Add paths to sys.path to import engines
sys.path.append(os.path.join(os.path.dirname(__file__), '../../core/market-structure-engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), '../../core/smc-engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), '../../core/indicator-engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), '../../core/mtf-engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), '../../core/decision-engine'))
sys.path.append(os.path.join(os.path.dirname(__file__), '../../ai/explanation-engine'))

from structure_tracker import StructureTracker
from smc_engine import SMCEngine
from indicator_engine import IndicatorEngine
from mtf_engine import MTFEngine
from decision_engine import DecisionEngine
from explanation_engine import ExplanationEngine

import json
from utils.candle_normalizer import normalize_history

class Pipeline:
    def __init__(self, engine_manager, event_bus):
        self.em = engine_manager
        self.bus = event_bus
        self.running = False
        
        self._init_engines()
        
    def _init_engines(self):
        try:
            self.em.update_status("MarketStructure", "Initializing")
            self.ms_tracker = StructureTracker()
            self.em.update_status("MarketStructure", "Waiting")
            
            self.em.update_status("SMC", "Initializing")
            self.smc_engine = SMCEngine()
            self.em.update_status("SMC", "Waiting")
            
            self.em.update_status("Indicators", "Initializing")
            self.ind_engine = IndicatorEngine()
            self.em.update_status("Indicators", "Waiting")
            
            self.em.update_status("MTF", "Initializing")
            self.mtf_engine = MTFEngine()
            self.em.update_status("MTF", "Waiting")
            
            self.em.update_status("Decision", "Initializing")
            self.decision_engine = DecisionEngine()
            self.em.update_status("Decision", "Waiting")
            
            self.em.update_status("GPT", "Initializing")
            self.gpt_engine = ExplanationEngine()
            self.em.update_status("GPT", "Waiting")
            
        except Exception as e:
            pass
            
    def process_frame_data(self, raw_ohlc):
        results = {}
        performance = {}
        
        # 0. Normalization & Validation
        try:
            ohlc_data = normalize_history(raw_ohlc)
        except Exception as e:
            print(json.dumps({
                "type": "VALIDATION_ERROR",
                "engine": "Pipeline",
                "message": f"Failed to normalize OHLC: {str(e)}",
                "trace": traceback.format_exc()
            }))
            return None

        # 1. Market Structure
        ms_out = {}
        try:
            self.em.update_status("MarketStructure", "Running")
            t0 = time.time()
            ms_out = self.ms_tracker.update(ohlc_data)
            performance['ms_latency'] = (time.time() - t0) * 1000
            results['market_structure'] = ms_out
            self.em.update_status("MarketStructure", "Waiting")
        except Exception as e:
            print(json.dumps({"type": "ENGINE_ERROR", "engine": "MarketStructure", "message": str(e), "trace": traceback.format_exc()}))
            self.em.update_status("MarketStructure", "Error")

        # 2. SMC
        smc_out = {}
        try:
            self.em.update_status("SMC", "Running")
            t0 = time.time()
            smc_out = self.smc_engine.analyze(ohlc_data, ms_out)
            performance['smc_latency'] = (time.time() - t0) * 1000
            results['smc'] = smc_out
            self.em.update_status("SMC", "Waiting")
        except Exception as e:
            print(json.dumps({"type": "ENGINE_ERROR", "engine": "SMC", "message": str(e), "trace": traceback.format_exc()}))
            self.em.update_status("SMC", "Error")

        # 3. Indicators
        ind_out = {}
        try:
            self.em.update_status("Indicators", "Running")
            t0 = time.time()
            ind_out = self.ind_engine.calculate_all(ohlc_data)
            performance['ind_latency'] = (time.time() - t0) * 1000
            results['indicators'] = ind_out
            self.em.update_status("Indicators", "Waiting")
        except Exception as e:
            print(json.dumps({"type": "ENGINE_ERROR", "engine": "Indicators", "message": str(e), "trace": traceback.format_exc()}))
            self.em.update_status("Indicators", "Error")

        # 4. MTF
        mtf_out = {}
        try:
            self.em.update_status("MTF", "Running")
            t0 = time.time()
            mtf_payload = {
                "15m": {"market_structure": ms_out, "smc": smc_out, "indicators": ind_out},
                "5m": {"market_structure": ms_out, "smc": smc_out, "indicators": ind_out},
                "1m": {"market_structure": ms_out, "smc": smc_out, "indicators": ind_out}
            }
            mtf_out = self.mtf_engine.analyze(mtf_payload)
            performance['mtf_latency'] = (time.time() - t0) * 1000
            results['mtf'] = mtf_out
            self.em.update_status("MTF", "Waiting")
        except Exception as e:
            print(json.dumps({"type": "ENGINE_ERROR", "engine": "MTF", "message": str(e), "trace": traceback.format_exc()}))
            self.em.update_status("MTF", "Error")

        # 5. Decision
        decision_out = {}
        try:
            self.em.update_status("Decision", "Running")
            t0 = time.time()
            decision_payload = {
                "ohlc": ohlc_data,
                "market_structure": ms_out,
                "smc": smc_out,
                "indicators": ind_out,
                "mtf": mtf_out
            }
            decision_out = self.decision_engine.analyze(decision_payload)
            performance['decision_latency'] = (time.time() - t0) * 1000
            results['decision'] = decision_out
            self.em.update_status("Decision", "Waiting")
        except Exception as e:
            print(json.dumps({"type": "ENGINE_ERROR", "engine": "Decision", "message": str(e), "trace": traceback.format_exc()}))
            self.em.update_status("Decision", "Error")

        # 6. AI Explanation
        gpt_out = {}
        try:
            self.em.update_status("GPT", "Running")
            t0 = time.time()
            gpt_out = self.gpt_engine.explain(decision_out, ms_out, smc_out, ind_out, mtf_out)
            performance['gpt_latency'] = (time.time() - t0) * 1000
            results['gpt'] = gpt_out
            self.em.update_status("GPT", "Waiting")
        except Exception as e:
            print(json.dumps({"type": "ENGINE_ERROR", "engine": "GPT", "message": str(e), "trace": traceback.format_exc()}))
            self.em.update_status("GPT", "Error")

        results['performance'] = performance
        return results
