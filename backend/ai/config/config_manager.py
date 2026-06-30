import os
from typing import Dict, Any, Optional
try:
    import yaml
except ImportError:
    yaml = None

from .config_schema import AIConfig
from ..providers.provider_types import ProviderType
from .task_types import TaskType, SelectionStrategy

class ConfigManager:
    """Manages AI routing configuration from multiple sources with defined precedence"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._config = AIConfig()
            cls._instance._runtime_overrides = {}
            cls._instance.reload()
        return cls._instance

    def reload(self):
        """Loads configuration in order of precedence: YAML -> ENV -> Runtime"""
        config_data = {}
        
        # 1. Load from YAML (Lowest Priority)
        yaml_path = os.environ.get("AI_CONFIG_PATH", "ai_config.yaml")
        if yaml and os.path.exists(yaml_path):
            try:
                with open(yaml_path, 'r') as f:
                    yaml_data = yaml.safe_load(f)
                    if yaml_data:
                        config_data.update(yaml_data)
            except Exception as e:
                print(f"Error loading YAML config: {e}")
                
        # 2. Load from Environment Variables (Medium Priority)
        if os.environ.get("AI_OFFLINE_MODE") == "1":
            config_data['offline_mode'] = True
        
        # 3. Apply Runtime Overrides (Dashboard) (Highest Priority)
        config_data.update(self._runtime_overrides)
        
        # Parse into immutable AIConfig
        try:
            self._config = AIConfig(**config_data)
        except Exception as e:
            print(f"Config Validation Error: {e}. Falling back to default.")
            # Retain existing config if update is invalid
            
    def get_config(self) -> AIConfig:
        return self._config
        
    def set_override(self, key: str, value: Any) -> None:
        """Dashboard/Runtime override setting"""
        self._runtime_overrides[key] = value
        self.reload()
        
    def clear_overrides(self) -> None:
        self._runtime_overrides.clear()
        self.reload()
