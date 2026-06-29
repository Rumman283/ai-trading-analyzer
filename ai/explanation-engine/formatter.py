import json

class Formatter:
    def format_output(self, decision_json, llm_json_response):
        try:
            # Attempt to parse the LLM's JSON response
            llm_data = json.loads(llm_json_response)
        except Exception:
            # Fallback if LLM fails JSON generation
            llm_data = {
                "summary": "AI failed to generate valid explanation.",
                "reasons": [],
                "risks": ["Parser Error"],
                "marketContext": "Unknown"
            }
            
        return {
            "decision": decision_json.get("decision"),
            "confidence": decision_json.get("confidence"),
            "summary": llm_data.get("summary", ""),
            "reasons": llm_data.get("reasons", []),
            "risks": llm_data.get("risks", []),
            "marketContext": llm_data.get("marketContext", "")
        }
