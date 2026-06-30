import time
import hashlib
import json
from typing import Optional, Tuple
from ..context_schema import AIContext
from ..providers.unified_response import UnifiedAIResponse
from .reasoning_modes import ReasoningMode

class ReasoningCache:
    """Caches LLM responses based on market fingerprints with mode-specific TTL"""
    
    def __init__(self):
        self._cache = {} # dict mapping fingerprint -> (UnifiedAIResponse, expiry_timestamp)
        
    def _generate_fingerprint(self, context: AIContext, mode: ReasoningMode) -> str:
        """
        Creates a deterministic hash based strictly on the trading facts.
        We ignore timestamps and latency metrics because those change every tick,
        which would defeat the cache.
        """
        # Build a dict of only the things that matter for trading logic
        fingerprint_data = {
            "mode": mode.value,
            "symbol": context.metadata.symbol,
            "timeframe": context.metadata.timeframe,
            "candle": {
                "o": context.current_candle.open,
                "h": context.current_candle.high,
                "l": context.current_candle.low,
                "c": context.current_candle.close
            },
            "trend": context.market_structure.trend,
            # We can expand this, but a simple stable hash is required
            "last_bos_time": context.historical_context.last_bos.get("timestamp") if context.historical_context.last_bos else None,
            "rsi": context.indicators.rsi.get("current"),
        }
        
        stable_json = json.dumps(fingerprint_data, sort_keys=True)
        return hashlib.sha256(stable_json.encode('utf-8')).hexdigest()
        
    def _get_ttl_for_mode(self, mode: ReasoningMode) -> float:
        # SCALPING requires very fresh data, fast expiration
        if mode == ReasoningMode.SCALPING:
            return 10.0 # 10 seconds
        elif mode == ReasoningMode.SWING:
            return 300.0 # 5 minutes
        else:
            return 60.0 # 1 minute default
            
    def get(self, context: AIContext, mode: ReasoningMode) -> Tuple[Optional[UnifiedAIResponse], Optional[str]]:
        """Returns the cached response and the fingerprint hash, or None"""
        fp = self._generate_fingerprint(context, mode)
        
        if fp in self._cache:
            resp, expiry = self._cache[fp]
            if time.time() < expiry:
                return resp, fp
            else:
                del self._cache[fp] # Clean up expired
                
        return None, fp
        
    def set(self, fingerprint: str, response: UnifiedAIResponse, mode: ReasoningMode) -> None:
        """Stores the response in cache with appropriate TTL"""
        ttl = self._get_ttl_for_mode(mode)
        expiry = time.time() + ttl
        self._cache[fingerprint] = (response, expiry)
