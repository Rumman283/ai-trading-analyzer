import hashlib
import time
import json
from context_builder import ContextBuilder
from prompt_builder import PromptBuilder
from formatter import Formatter
from exp_validator import ExplanationValidator

class ExplanationEngine:
    def __init__(self):
        self.context_builder = ContextBuilder()
        self.prompt_builder = PromptBuilder()
        self.formatter = Formatter()
        self.validator = ExplanationValidator()
        self.cache = {}
        
    def _generate_cache_key(self, context_str):
        return hashlib.md5(context_str.encode()).hexdigest()
        
    def _mock_gpt_call(self, system_prompt, user_prompt):
        # In production, this would be an actual OpenAI API call.
        # We mock it here to allow offline benchmarking without API keys.
        time.sleep(0.5) # Simulate network latency
        tokens = len(system_prompt.split()) + len(user_prompt.split()) + 50
        
        mock_response = {
            "summary": "The market shows strong bullish alignment across multiple timeframes supported by institutional order flow.",
            "reasons": ["Bullish MS", "Unmitigated OB", "Discount Zone"],
            "risks": ["Upcoming news event", "Minor 1m pullback"],
            "marketContext": "Accumulation phase following a recent sell-side sweep."
        }
        return json.dumps(mock_response), tokens
        
    def explain(self, decision_json, ms_json, smc_json, ind_json, mtf_json):
        if not self.validator.validate(decision_json):
            return {"error": "Invalid Decision JSON"}
            
        start_time = time.time()
        
        # 1. Build tight context
        context_str = self.context_builder.build(decision_json, ms_json, smc_json, ind_json, mtf_json)
        
        # 2. Check Cache
        cache_key = self._generate_cache_key(context_str)
        if cache_key in self.cache:
            latency = (time.time() - start_time) * 1000
            return {
                "result": self.formatter.format_output(decision_json, self.cache[cache_key]),
                "metrics": {"cache_hit": True, "api_latency_ms": latency, "tokens": 0}
            }
            
        # 3. Build Prompts
        system_prompt, user_prompt = self.prompt_builder.build(context_str)
        
        # 4. Call GPT
        api_start = time.time()
        llm_json_response, tokens = self._mock_gpt_call(system_prompt, user_prompt)
        api_latency = (time.time() - api_start) * 1000
        
        # 5. Cache and Format
        self.cache[cache_key] = llm_json_response
        final_output = self.formatter.format_output(decision_json, llm_json_response)
        
        return {
            "result": final_output,
            "metrics": {"cache_hit": False, "api_latency_ms": api_latency, "tokens": tokens}
        }
