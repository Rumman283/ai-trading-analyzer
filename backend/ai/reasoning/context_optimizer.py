from typing import Any
from ..context_schema import AIContext
from .reasoning_modes import ReasoningMode

class ContextOptimizer:
    """Optimizes the AIContext payload by stripping unnecessary data based on the ReasoningMode to save tokens"""

    @staticmethod
    def optimize(context: AIContext, mode: ReasoningMode) -> AIContext:
        """Returns a modified (lighter) copy of the AIContext"""
        # Since AIContext is frozen, we will dump to a dict, prune it, and reconstruct
        # For this prototype, we'll implement a fast shallow prune
        ctx_dict = context.model_dump()
        
        # 1. Base optimizations for all modes (remove heavy internal lists if unnecessary)
        # e.g. prune the historical context lists if there are too many candles
        if 'historical_context' in ctx_dict and 'recent_history' in ctx_dict['historical_context']:
            # Keep only the last 50 candles to save tokens
            history = ctx_dict['historical_context']['recent_history']
            if len(history) > 50:
                ctx_dict['historical_context']['recent_history'] = history[-50:]
                
        # 2. Mode-specific optimizations
        if mode == ReasoningMode.SCALPING:
            # Scalping doesn't need 15m MTF details usually, trim it
            if 'multi_timeframe' in ctx_dict and 'tf_15m' in ctx_dict['multi_timeframe']:
                ctx_dict['multi_timeframe']['tf_15m'] = {}
                
        elif mode == ReasoningMode.SWING:
            # Swing doesn't need 1m granular history
            if 'multi_timeframe' in ctx_dict and 'tf_1m' in ctx_dict['multi_timeframe']:
                ctx_dict['multi_timeframe']['tf_1m'] = {}
                
        elif mode == ReasoningMode.TECHNICAL:
            # Drop image references and memory as it's purely technical
            ctx_dict['image_references'] = {}
            ctx_dict['memory_prep'] = {}

        # The reconstructed context will be smaller
        return AIContext(**ctx_dict)
