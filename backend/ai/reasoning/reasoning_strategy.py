from abc import ABC, abstractmethod
from typing import Optional
from ..context_schema import AIContext
from .reasoning_modes import ReasoningMode

class ReasoningStrategy(ABC):
    """Abstract Strategy Pattern for different Reasoning Modes"""
    
    @abstractmethod
    def pre_process(self, context: AIContext) -> AIContext:
        """Apply mode-specific transformations to the context before inference"""
        pass
        
    @abstractmethod
    def post_process(self, response: 'UnifiedAIResponse') -> 'UnifiedAIResponse':
        """Apply mode-specific adjustments to the response after inference"""
        pass

class TechnicalReasoningStrategy(ReasoningStrategy):
    def pre_process(self, context: AIContext) -> AIContext:
        # Technical mode does not need complex memory
        return context

    def post_process(self, response: 'UnifiedAIResponse') -> 'UnifiedAIResponse':
        return response

class ScalpingReasoningStrategy(ReasoningStrategy):
    def pre_process(self, context: AIContext) -> AIContext:
        # Scalping strategy ensures fast timeframes are prioritized in the prompt payload
        return context

    def post_process(self, response: 'UnifiedAIResponse') -> 'UnifiedAIResponse':
        # Scalping might artificially lower confidence if risk/reward is bad
        return response

class StrategyFactory:
    @staticmethod
    def get_strategy(mode: ReasoningMode) -> ReasoningStrategy:
        if mode == ReasoningMode.SCALPING:
            return ScalpingReasoningStrategy()
        else:
            return TechnicalReasoningStrategy()
