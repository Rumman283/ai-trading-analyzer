import json
from context_schema import AIContext
from prompt_builder import PromptBuilder

class ContextSerializer:
    def __init__(self):
        self.prompt_builder = PromptBuilder()

    def to_pretty_json(self, context: AIContext) -> str:
        """Detailed, human-readable JSON format for logs and debugging."""
        return context.model_dump_json(indent=4)

    def to_compact_json(self, context: AIContext) -> str:
        """Minified JSON format to save tokens for API calls."""
        return json.dumps(context.model_dump(exclude_none=True, mode='json'), separators=(',', ':'))

    def to_debug_json(self, context: AIContext) -> str:
        """Extracts only health, confidence, and flags for quick diagnostics."""
        debug_dict = {
            "metadata": context.metadata.model_dump(include={"context_id", "symbol", "timeframe"}, mode='json'),
            "engine_summary": context.engine_summary.model_dump(mode='json'),
            "ai_flags": context.ai_flags.model_dump(mode='json'),
            "confidence_scores": context.confidence_scores.model_dump(mode='json')
        }
        return json.dumps(debug_dict, indent=2)

    def to_prompt_json(self, context: AIContext) -> str:
        """Packages textual prompt templates along with compact data."""
        prompt_dict = {
            "system_context": self.prompt_builder.build_system_context(context),
            "technical_context": self.prompt_builder.build_technical_context(context),
            "market_narrative": self.prompt_builder.build_market_narrative(context),
            "compact_prompt": self.prompt_builder.build_compact_prompt(context),
            "raw_data": context.model_dump(exclude_none=True, mode='json')
        }
        return json.dumps(prompt_dict, separators=(',', ':'))
