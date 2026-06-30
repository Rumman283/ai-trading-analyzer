import time
import traceback
import sys
import os

# Add paths to sys.path to import engines
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../core/market-structure-engine')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../core/smc-engine')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../core/indicator-engine')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../core/mtf-engine')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../core/decision-engine')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../ai/explanation-engine')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../ai')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))) # Add backend root

from structure_tracker import StructureTracker
from smc_engine import SMCEngine
from indicator_engine import IndicatorEngine
from mtf_engine import MTFEngine
from decision_engine import DecisionEngine
from explanation_engine import ExplanationEngine

from ai.context_builder import ContextBuilder as AIContextBuilder

from ai.config.config_manager import ConfigManager
from ai.config.routing_engine import RoutingEngine
from ai.providers.provider_manager import ProviderManager
from ai.reasoning.reasoning_engine import ReasoningEngine
from ai.reasoning.reasoning_modes import ReasoningMode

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
            
            self.em.update_status("AIContext", "Initializing")
            self.context_builder = AIContextBuilder()
            self.em.update_status("AIContext", "Waiting")
            
            self.em.update_status("ReasoningEngine", "Initializing")
            self.config_manager = ConfigManager()
            # Force Mock Provider for integration testing without external requests
            self.config_manager.set_override("default_provider", "MOCK")
            self.config_manager.set_override("offline_mode", True)
            
            self.routing_engine = RoutingEngine(self.config_manager)
            self.reasoning_engine = ReasoningEngine(self.routing_engine) 
            self.em.update_status("ReasoningEngine", "Waiting")

            
        except Exception as e:
            print(f"Error initializing engines: {e}")
            import traceback
            traceback.print_exc()
            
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

        # 7. AI Context Engine (Step 14)
        ai_context = {}
        try:
            self.em.update_status("AIContext", "Running")
            t0 = time.time()
            engine_outputs = {
                "metadata": {"symbol": "EURUSD", "timeframe": "1m", "processing_timestamp": time.time()},
                "current_candle": ohlc_data[-1] if ohlc_data else {},
                "market_structure": ms_out,
                "smc": smc_out,
                "indicators": ind_out,
                "multi_timeframe": mtf_out,
                "decision": decision_out,
                "performance": performance,
                "ohlc_history": ohlc_data
            }
            ctx = self.context_builder.build_context(engine_outputs)
            performance['context_latency'] = (time.time() - t0) * 1000
            
            # Serialize completely as JSON dictionaries for IPC bridging
            results['ai_context'] = ctx.model_dump(mode='json')
            self.em.update_status("AIContext", "Waiting")
        except Exception as e:
            print(json.dumps({"type": "ENGINE_ERROR", "engine": "AIContext", "message": str(e), "trace": traceback.format_exc()}))
            self.em.update_status("AIContext", "Error")

        # 8. AI Reasoning Engine (Step 18)
        if 'ai_context' in results and 'ctx' in locals():
            try:
                self.em.update_status("ReasoningEngine", "Running")
                t0 = time.time()
                # Run Reasoning Engine in TECHNICAL mode
                ai_resp, ai_trace = self.reasoning_engine.analyze(ctx, ReasoningMode.TECHNICAL)
                performance['reasoning_latency'] = (time.time() - t0) * 1000
                
                # Append output to pipeline result
                results['reasoning'] = {
                    'response': ai_resp.model_dump(mode='json'),
                    'trace': ai_trace.model_dump(mode='json'),
                    'metrics': self.reasoning_engine.get_metrics()
                }
                
                # Attach routing data for dashboard
                routing_status = self.routing_engine.get_status()
                routing_status['current_task'] = "REASONING"
                routing_status['current_provider'] = ai_resp.provider
                results['routing'] = routing_status
                
                self.em.update_status("ReasoningEngine", "Waiting")
            except Exception as e:
                print(json.dumps({"type": "ENGINE_ERROR", "engine": "ReasoningEngine", "message": str(e), "trace": traceback.format_exc()}))
                self.em.update_status("ReasoningEngine", "Error")

        results['performance'] = performance
        return results
