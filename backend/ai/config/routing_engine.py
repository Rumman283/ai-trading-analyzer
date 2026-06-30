import time
import traceback
import sys
from typing import Dict, Any, List
from .task_types import TaskType
from .config_manager import ConfigManager
from .provider_selector import ProviderSelector
from .fallback_manager import FallbackManager
from ..providers.provider_manager import ProviderManager
from ..context_schema import AIContext
from ..providers.unified_response import UnifiedAIResponse
from ..providers.provider_types import ProviderType

class RoutingEngine:
    """Core engine orchestrating AI task routing, execution, and cascading fallbacks"""
    
    def __init__(self, config_manager: ConfigManager):
        self.config_manager = config_manager
        self.provider_manager = ProviderManager()
        self.last_fallback: ProviderType = ProviderType.UNKNOWN
        self.routing_history: List[Dict[str, Any]] = []

    def execute_task(self, task_type: TaskType, ai_context: AIContext) -> UnifiedAIResponse:
        """Executes an AI task by routing it to the appropriate provider and cascading if needed"""
        t0 = time.time()
        config = self.config_manager.get_config()
        
        # 1. Select initial provider
        primary_provider = ProviderSelector.select_best(task_type, config)
        
        if not primary_provider:
            return UnifiedAIResponse(
                warnings=[f"ROUTING_ERROR: No capable provider found for {task_type}"],
                latency_ms=(time.time() - t0) * 1000
            )

        # Build execution chain (Primary + Fallbacks)
        execution_chain = [primary_provider] + FallbackManager.get_fallback_chain(primary_provider, config)
        
        # 2. Try executing down the chain
        for provider_type in execution_chain:
            try:
                # Set active provider
                success = self.provider_manager.set_active_provider(
                    provider_type, 
                    {"temperature": config.temperature, "max_tokens": config.max_tokens}
                )
                if not success:
                    continue
                    
                # Execute
                response = self.provider_manager.analyze(ai_context)
                
                # Check if it was a graceful Provider crash inside unified response
                if any("PROVIDER_ERROR" in w or "PROVIDER_CRASH" in w for w in response.warnings):
                    raise RuntimeError("Provider failed gracefully via warnings cascade")
                    
                # Track successful execution route
                self.routing_history.append({
                    "task": task_type,
                    "provider": provider_type,
                    "status": "SUCCESS",
                    "latency": response.latency_ms
                })
                
                return response
                
            except Exception as e:
                # Log failure, continue to next fallback
                self.last_fallback = provider_type
                self.routing_history.append({
                    "task": task_type,
                    "provider": provider_type,
                    "status": "FAILED",
                    "error": str(e)
                })
                print(f"RoutingEngine failed on {provider_type}: {str(e)}", file=sys.stderr)
                import traceback
                traceback.print_exc(file=sys.stderr)
                continue
                
        # 3. All fallbacks failed
        return UnifiedAIResponse(
            warnings=[f"ROUTING_FATAL: All providers in cascade failed for {task_type}"],
            latency_ms=(time.time() - t0) * 1000
        )

    def get_status(self) -> Dict[str, Any]:
        """Returns routing telemetry for the dashboard"""
        config = self.config_manager.get_config()
        return {
            "offline_mode": config.offline_mode,
            "strategy": config.selection_strategy,
            "current_provider": self.provider_manager.get_active_provider_type() or ProviderType.UNKNOWN,
            "last_fallback": self.last_fallback,
            "health": self.provider_manager.health_check().model_dump() if self.provider_manager.get_active_provider_type() else None
        }
