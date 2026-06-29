class PromptBuilder:
    def build(self, context_str):
        system_prompt = (
            "You are a master institutional trading analyst. "
            "You must EXPLAIN the mathematical trading decision already made by the deterministic system. "
            "CRITICAL RULES: "
            "1. You CANNOT change the decision. If the system says UP, you explain why it's UP. If it says NO TRADE, explain why. "
            "2. Do NOT provide financial advice. "
            "3. Format your response STRICTLY as valid JSON matching this schema: "
            "{\"summary\": \"string\", \"reasons\": [\"string\"], \"risks\": [\"string\"], \"marketContext\": \"string\"}"
        )
        
        user_prompt = f"Analyze the following deterministic engine output and provide the explanation JSON.\n\nDATA:\n{context_str}"
        
        return system_prompt, user_prompt
