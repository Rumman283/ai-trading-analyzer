import os
import time
from typing import Dict, Any, Optional

from openai import OpenAI, APIError, APIConnectionError, RateLimitError, APITimeoutError
from openai import __version__ as openai_version

from ..context_schema import AIContext
from ..prompt_builder import PromptBuilder
from .base_provider import BaseProvider
from .provider_types import ProviderStatus, ProviderType
from .provider_metadata import ProviderMetadata, ProviderCapabilities, ProviderHealth
from .unified_response import UnifiedAIResponse
from .exceptions import ProviderExecutionError, ProviderInitializationError

class OpenAIProvider(BaseProvider):
    """Implementation for OpenAI models using the Responses API (client.beta.chat.completions.parse)"""
    
    def __init__(self):
        self.client: Optional[OpenAI] = None
        self.model: str = ""
        self.timeout: float = 30.0
        self.temperature: float = 0.7
        self.max_tokens: int = 4096

    def initialize(self, config: Dict[str, Any]) -> bool:
        """Initialize the OpenAI client using environment or passed config"""
        api_key = config.get("OPENAI_API_KEY") or os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ProviderInitializationError("OPENAI_API_KEY is not set")
            
        base_url = config.get("OPENAI_BASE_URL") or os.environ.get("OPENAI_BASE_URL")
        self.model = config.get("OPENAI_MODEL") or os.environ.get("OPENAI_MODEL")
        if not self.model:
            raise ProviderInitializationError("OPENAI_MODEL is not set. No hardcoded default is allowed.")
            
        self.timeout = float(config.get("OPENAI_TIMEOUT") or os.environ.get("OPENAI_TIMEOUT") or 30.0)
        
        # Runtime execution settings
        self.temperature = config.get("temperature", 0.7)
        self.max_tokens = config.get("max_tokens", 4096)
        
        try:
            self.client = OpenAI(
                api_key=api_key,
                base_url=base_url,
                timeout=self.timeout
            )
            return True
        except Exception as e:
            raise ProviderInitializationError(f"Failed to initialize OpenAI client: {e}")

    def analyze(self, ai_context: AIContext) -> UnifiedAIResponse:
        self.validate()
        t0 = time.time()
        
        # 1. Use the existing prompt builder
        system_prompt, user_prompt = PromptBuilder.build(ai_context)
        
        try:
            # 2. Use the official stable Chat Completions API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )
            
            # 3. Handle Refusals and parsing
            choice = response.choices[0]
            if choice.message.refusal:
                raise ProviderExecutionError(f"Model refused request: {choice.message.refusal}")
                
            raw_content = choice.message.content
            if not raw_content:
                raise ProviderExecutionError("Received empty response from OpenAI")
                
            # 4. Extract parsed Pydantic object
            parsed_response = UnifiedAIResponse.model_validate_json(raw_content)
            
            # 5. Calculate Telemetry
            latency = (time.time() - t0) * 1000
            p_tokens = response.usage.prompt_tokens if response.usage else 0
            c_tokens = response.usage.completion_tokens if response.usage else 0
            
            # Simple cost estimate (assuming standard $5/$15 per 1M tokens for gpt-4o for telemetry purposes)
            # In a production system, this would use a dynamic pricing table
            cost = (p_tokens * 0.000005) + (c_tokens * 0.000015)
            
            # 6. Inject Telemetry into the immutable response
            final_response = parsed_response.model_copy(update={
                'latency_ms': latency,
                'prompt_tokens': p_tokens,
                'completion_tokens': c_tokens,
                'estimated_cost': cost,
                'provider': "OPENAI",
                'model': response.model,
                'request_id': getattr(response, '_request_id', None),
                'response_id': response.id,
                'finish_reason': choice.finish_reason
            })
            
            # 7. Log Telemetry
            print(f"[OpenAIProvider] Model: {self.model} | Latency: {latency:.2f}ms | Tokens: {p_tokens}+{c_tokens} | Cost: ${cost:.6f}")
            
            return final_response
            
        except APITimeoutError as e:
            raise ProviderExecutionError(f"OpenAI Timeout: {e}")
        except RateLimitError as e:
            raise ProviderExecutionError(f"OpenAI Rate Limit: {e}")
        except APIConnectionError as e:
            raise ProviderExecutionError(f"OpenAI Connection Error: {e}")
        except APIError as e:
            raise ProviderExecutionError(f"OpenAI API Error: {e}")
        except Exception as e:
            # Catch Pydantic validation errors or unexpected SDK errors
            raise ProviderExecutionError(f"Unexpected error during OpenAI completion: {e}")

    def validate(self) -> bool:
        if not self.client:
            raise ProviderExecutionError("OpenAI client is not initialized")
        return True

    def health_check(self) -> ProviderHealth:
        if not self.client:
            return ProviderHealth(status=ProviderStatus.OFFLINE, message="Not initialized")
        try:
            t0 = time.time()
            # Fast ping using models.list
            self.client.models.list(timeout=5.0)
            return ProviderHealth(status=ProviderStatus.HEALTHY, latency_ms=(time.time() - t0)*1000)
        except Exception as e:
            return ProviderHealth(status=ProviderStatus.DEGRADED, message=str(e), last_error=str(e))

    def stream(self, ai_context: AIContext) -> Any:
        raise NotImplementedError("Streaming not yet implemented for OpenAI")
        
    def cancel(self) -> None:
        pass

    def shutdown(self) -> None:
        if self.client:
            self.client.close()
            
    def get_metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            provider_name="OPENAI",
            provider_version=openai_version,
            vendor="OpenAI",
            endpoint="api.openai.com",
            supports_local=False,
            supports_cloud=True,
            capabilities=ProviderCapabilities(
                vision=True,          # Vision declared for future GPT Vision support
                reasoning=True,
                streaming=True,
                json_mode=True,
                max_tokens=4096,
                context_window=128000
            )
        )
