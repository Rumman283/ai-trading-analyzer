import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Allow direct imports for testing
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../backend')))

from ai.providers.openai_provider import OpenAIProvider
from ai.context_schema import AIContext, MetadataSchema
from ai.providers.unified_response import UnifiedAIResponse
from ai.providers.exceptions import ProviderExecutionError, ProviderInitializationError
from ai.providers.provider_types import ProviderStatus
from openai import APITimeoutError, RateLimitError

class TestOpenAIProvider(unittest.TestCase):

    def setUp(self):
        self.provider = OpenAIProvider()
        self.mock_config = {
            "OPENAI_API_KEY": "sk-mock-key",
            "OPENAI_MODEL": "gpt-4o",
            "temperature": 0.5
        }
        
    def test_initialization_success(self):
        success = self.provider.initialize(self.mock_config)
        self.assertTrue(success)
        self.assertEqual(self.provider.model, "gpt-4o")
        self.assertEqual(self.provider.temperature, 0.5)
        self.assertIsNotNone(self.provider.client)

    def test_initialization_missing_key(self):
        with self.assertRaises(ProviderInitializationError):
            self.provider.initialize({"OPENAI_API_KEY": ""})
            
    def test_health_check_success(self):
        self.provider.initialize(self.mock_config)
        self.provider.client = MagicMock()
        self.provider.client.models.list = MagicMock()
        
        health = self.provider.health_check()
        self.assertEqual(health.status, ProviderStatus.HEALTHY)
        self.assertTrue(self.provider.client.models.list.called)
        
    @patch('ai.providers.openai_provider.PromptBuilder')
    def test_analyze_success(self, mock_prompt_builder):
        mock_prompt_builder.build.return_value = ("System Prompt", "User Prompt")
        self.provider.initialize(self.mock_config)
        
        # Mocking the client.chat.completions.create structure
        mock_client = MagicMock()
        self.provider.client = mock_client
        
        mock_response = MagicMock()
        mock_choice = MagicMock()
        mock_choice.message.refusal = None
        
        # Mock the raw JSON string content
        mock_choice.message.content = '{"summary": "Bullish", "trend": "BULLISH", "recommendation": "BUY"}'
        mock_choice.finish_reason = "stop"
        mock_response.choices = [mock_choice]
        mock_response.usage.prompt_tokens = 100
        mock_response.usage.completion_tokens = 50
        mock_response.model = "gpt-4o-mock"
        mock_response.id = "resp-123"
        
        mock_client.chat.completions.create.return_value = mock_response
        
        ctx = AIContext(metadata=MetadataSchema(symbol="TEST", timeframe="1m", processing_timestamp=0))
        result = self.provider.analyze(ctx)
        
        self.assertEqual(result.summary, "Bullish")
        self.assertEqual(result.trend, "BULLISH")
        self.assertEqual(result.provider, "OPENAI")
        self.assertEqual(result.model, "gpt-4o-mock")
        self.assertEqual(result.response_id, "resp-123")
        self.assertGreater(result.estimated_cost, 0)
        self.assertEqual(result.prompt_tokens, 100)
        self.assertEqual(result.completion_tokens, 50)
        
    @patch('ai.providers.openai_provider.PromptBuilder')
    def test_analyze_rate_limit(self, mock_prompt_builder):
        mock_prompt_builder.build.return_value = ("System", "User")
        self.provider.initialize(self.mock_config)
        
        mock_client = MagicMock()
        self.provider.client = mock_client
        
        # Simulate rate limit
        mock_request = MagicMock()
        mock_client.chat.completions.create.side_effect = RateLimitError("Rate limit exceeded", response=mock_request, body={})
        
        ctx = AIContext(metadata=MetadataSchema(symbol="TEST", timeframe="1m", processing_timestamp=0))
        
        with self.assertRaises(ProviderExecutionError) as context:
            self.provider.analyze(ctx)
            
        self.assertIn("Rate Limit", str(context.exception))

if __name__ == '__main__':
    unittest.main()
