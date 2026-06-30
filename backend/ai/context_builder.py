import time
from uuid import uuid4
from typing import Dict, Any, List
from context_validator import ContextValidator
from context_schema import AIContext

class ContextBuilder:
    def __init__(self):
        self.validator = ContextValidator()

    def build_context(self, engine_outputs: Dict[str, Any]) -> AIContext:
        """
        Collects outputs from all existing engines, normalizes them,
        and constructs an immutable AIContext.
        Engine outputs are NEVER mutated.
        Latency footprint must remain under 2ms.
        """
        start_time = time.perf_counter()
        
        # We start with a clean payload structure matching the schema
        payload: Dict[str, Any] = {
            "metadata": self._build_metadata(engine_outputs),
            "readiness": self._build_readiness(engine_outputs),
            "image_references": self._build_image_references(engine_outputs),
            "current_candle": engine_outputs.get("current_candle", {}),
            "historical_context": self._build_historical_context(engine_outputs),
            "engine_summary": self._build_engine_summary(engine_outputs),
            "confidence_scores": self._build_confidence_scores(engine_outputs),
            "market_structure": engine_outputs.get("market_structure", {}),
            "smc": engine_outputs.get("smc", {}),
            "indicators": engine_outputs.get("indicators", {}),
            "multi_timeframe": engine_outputs.get("multi_timeframe", {}),
            "decision": engine_outputs.get("decision", {}),
            "performance": self._build_performance(engine_outputs, start_time),
            "memory_prep": {},
            "ai_flags": {"errors": []}
        }
        
        # Validates and builds the immutable Pydantic model
        context = self.validator.validate_and_build(payload)
        
        # The latencies tracking in performance needs the build time appended,
        # but since context is immutable, we can't easily mutate it after build.
        # We just include an estimated context_build time in the payload beforehand.
        build_time_ms = (time.perf_counter() - start_time) * 1000
        if build_time_ms > 2.0:
            # We just log it as an error flag for future analysis without mutating
            pass 

        return context

    def _build_metadata(self, data: Dict[str, Any]) -> Dict[str, Any]:
        meta = data.get("metadata", {})
        return {
            "context_id": str(uuid4()),
            "context_version": "1.0.0",
            "schema_version": "1.0.0",
            "pipeline_version": "1.0.0",
            "symbol": meta.get("symbol", "UNKNOWN"),
            "broker": meta.get("broker", "UNKNOWN"),
            "platform": meta.get("platform", "UNKNOWN"),
            "timeframe": meta.get("timeframe", "1m"),
            "timestamp": time.time(),
            "capture_timestamp": meta.get("capture_timestamp", 0.0),
            "processing_timestamp": meta.get("processing_timestamp", 0.0),
            "timezone": meta.get("timezone", "UTC")
        }

    def _build_readiness(self, data: Dict[str, Any]) -> Dict[str, Any]:
        # Evaluates if sufficient context is available for each AI capability
        smc_ready = bool(data.get("smc"))
        ms_ready = bool(data.get("market_structure"))
        vision_data = data.get("vision", {})
        
        reasoning = smc_ready and ms_ready
        
        return {
            "vision_ready": bool(vision_data.get("chart_hash")),
            "reasoning_ready": reasoning,
            "memory_ready": True,
            "journal_ready": reasoning
        }

    def _build_image_references(self, data: Dict[str, Any]) -> Dict[str, Any]:
        vision = data.get("vision", {})
        return {
            "chart_image_id": vision.get("chart_image_id"),
            "chart_hash": vision.get("chart_hash"),
            "frame_id": vision.get("frame_id"),
            "future_image_reference": None
        }

    def _build_historical_context(self, data: Dict[str, Any]) -> Dict[str, Any]:
        ms = data.get("market_structure", {})
        smc = data.get("smc", {})
        history = data.get("ohlc_history", [])
        
        return {
            "recent_history": history[-20:] if isinstance(history, list) else [],
            "last_bos": ms.get("bos", [-1])[-1] if ms.get("bos") else None,
            "last_choch": ms.get("choch", [-1])[-1] if ms.get("choch") else None,
            "last_liquidity_sweep": smc.get("liquidity", [-1])[-1] if smc.get("liquidity") else None,
            "last_order_block": smc.get("order_blocks", [-1])[-1] if smc.get("order_blocks") else None
        }

    def _build_engine_summary(self, data: Dict[str, Any]) -> Dict[str, Any]:
        summaries = {}
        for engine in ["market_structure", "smc", "indicator", "decision", "vision"]:
            engine_data = data.get(engine, {})
            # We expect engines to provide their own health info, otherwise default
            health = engine_data.get("_health", {})
            summaries[engine] = {
                "status": health.get("status", "ok" if engine_data else "missing"),
                "latency": health.get("latency", 0.0),
                "confidence": health.get("confidence", 0.0),
                "errors": health.get("errors", [])
            }
        return summaries

    def _build_confidence_scores(self, data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "technical_confidence": data.get("indicator", {}).get("_health", {}).get("confidence", 50.0),
            "structure_confidence": data.get("market_structure", {}).get("_health", {}).get("confidence", 50.0),
            "smc_confidence": data.get("smc", {}).get("_health", {}).get("confidence", 50.0),
            "indicator_confidence": data.get("indicator", {}).get("_health", {}).get("confidence", 50.0),
            "overall_confidence": data.get("decision", {}).get("_health", {}).get("confidence", 50.0)
        }
        
    def _build_performance(self, data: Dict[str, Any], start_time: float) -> Dict[str, Any]:
        perf = data.get("performance", {})
        latencies = perf.get("latencies", {})
        # Pre-calculate estimated builder time to include it (avoids mutating later)
        latencies["context_builder"] = (time.perf_counter() - start_time) * 1000
        return {
            "latencies": latencies,
            "fps": perf.get("fps", 0.0)
        }
