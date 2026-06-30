import time
from typing import Dict, Any, Tuple
from ..context_schema import AIContext
from ..config.routing_engine import RoutingEngine
from ..config.task_types import TaskType
from ..providers.unified_response import UnifiedAIResponse
from ..prompt_builder import PromptBuilder
from .reasoning_modes import ReasoningMode
from .reasoning_metrics import ReasoningMetrics, ReasoningTrace
from .context_optimizer import ContextOptimizer
from .reasoning_cache import ReasoningCache
from .response_validator import ResponseValidator
from .reasoning_strategy import StrategyFactory

class ReasoningEngine:
    """Provider-independent engine that implements caching, optimization, and multi-stage logic"""
    
    def __init__(self, routing_engine: RoutingEngine):
        self.routing_engine = routing_engine
        self.cache = ReasoningCache()
        self.metrics = ReasoningMetrics()
        
    def analyze(self, raw_context: AIContext, mode: ReasoningMode = ReasoningMode.TECHNICAL) -> Tuple[UnifiedAIResponse, ReasoningTrace]:
        t_start = time.time()
        trace = ReasoningTrace(mode=mode)
        
        # 1. Strategy Pre-processing
        strategy = StrategyFactory.get_strategy(mode)
        preprocessed_context = strategy.pre_process(raw_context)
        
        # 2. Optimization
        t_opt = time.time()
        optimized_context = ContextOptimizer.optimize(preprocessed_context, mode)
        trace.optimization_latency = (time.time() - t_opt) * 1000
        
        # 3. Cache Check
        cached_response, fingerprint = self.cache.get(optimized_context, mode)
        if cached_response:
            self.metrics.cache_hits += 1
            trace.cache_status = "HIT"
            # Return cached directly
            trace.provider_latency = 0
            self._finalize_metrics(time.time() - t_start, 0)
            return cached_response, trace
            
        self.metrics.cache_misses += 1
        trace.cache_status = "MISS"
        
        # 4. Prompt Generation (Metrics tracking)
        # We assume PromptBuilder internally handles the logic. Here we just measure the overhead if any.
        t_prompt = time.time()
        # PromptBuilder is used directly by the provider in our current architecture
        # Wait, the prompt says "Reuse the existing PromptBuilder... Reasoning Engine -> Provider Manager"
        # However, PromptBuilder takes AIContext. ProviderManager takes AIContext.
        # So we just pass the optimized context to ProviderManager.
        trace.prompt_latency = (time.time() - t_prompt) * 1000
        
        # 5. Future Multi-Stage Architecture hook (Reasoner -> Critic -> Reviewer)
        # Currently we just do a single pass (Reasoner)
        trace.stage = "REASONER"
        
        # 6. Execution via RoutingEngine
        t_prov = time.time()
        raw_response = self.routing_engine.execute_task(TaskType.REASONING, optimized_context)
        trace.provider_latency = (time.time() - t_prov) * 1000
        self.metrics.provider_used = raw_response.provider
        
        # 7. Post-processing Strategy
        processed_response = strategy.post_process(raw_response)
        
        # 8. Validation
        t_val = time.time()
        is_valid, errors = ResponseValidator.validate(processed_response)
        trace.validation_latency = (time.time() - t_val) * 1000
        
        if not is_valid:
            self.metrics.validation_failures += 1
            trace.validation_status = "FAILED"
            trace.validation_errors = errors
            # Handle validation failure (in a real system, might trigger a retry via FallbackManager)
            # For now, we attach warnings
            warnings = processed_response.warnings + errors
            processed_response = processed_response.model_copy(update={'warnings': warnings})
        else:
            trace.validation_status = "SUCCESS"
            # 9. Cache Set on Success
            self.cache.set(fingerprint, processed_response, mode)
            
        self._finalize_metrics(time.time() - t_start, raw_response.latency_ms)
        return processed_response, trace

    def _finalize_metrics(self, total_latency: float, provider_latency: float):
        self.metrics.reasoning_latency_ms = total_latency * 1000
        # Other metrics are updated dynamically
        
    def get_metrics(self) -> Dict[str, Any]:
        return self.metrics.model_dump()
