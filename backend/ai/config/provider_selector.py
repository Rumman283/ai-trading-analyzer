from typing import List, Optional
from ..providers.provider_registry import ProviderRegistry
from ..providers.provider_types import ProviderType
from .config_schema import AIConfig
from .task_types import TaskType, SelectionStrategy

class ProviderSelector:
    """Selects the best provider based on capability, priority, and offline state"""
    
    @staticmethod
    def select_best(task_type: TaskType, config: AIConfig) -> Optional[ProviderType]:
        
        # 1. Manual Routing (if specified in task_routes)
        if config.selection_strategy == SelectionStrategy.MANUAL:
            return config.task_routes.get(task_type, config.default_provider)
            
        # 2. Offline Mode Routing
        candidates = ProviderRegistry.list()
        if config.offline_mode:
            candidates = [
                p for p in candidates 
                if ProviderRegistry.get(p)().get_metadata().supports_local
            ]
        
        if not candidates:
            return None
            
        # 3. Capability Filtering based on task type
        capable_candidates = []
        for p in candidates:
            provider_class = ProviderRegistry.get(p)
            metadata = provider_class().get_metadata()
            caps = metadata.capabilities
            
            # Simple capability matching example
            is_capable = True
            if task_type == TaskType.VISION and not caps.vision:
                is_capable = False
            if task_type == TaskType.REASONING and not caps.reasoning:
                is_capable = False
                
            if is_capable:
                capable_candidates.append(p)
                
        if not capable_candidates:
            return None
            
        # 4. Priority Scoring
        # Higher score is better. Default is 0.
        scored_candidates = sorted(
            capable_candidates,
            key=lambda p: config.provider_priorities.get(p, 0),
            reverse=True
        )
        
        return scored_candidates[0]
