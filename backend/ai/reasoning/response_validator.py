from typing import Tuple, List
from ..providers.unified_response import UnifiedAIResponse

class ResponseValidator:
    """Validates the schema and trading logic of the AI response to ensure it's safe for the pipeline"""

    @staticmethod
    def validate(response: UnifiedAIResponse) -> Tuple[bool, List[str]]:
        """Returns (is_valid, list_of_errors)"""
        errors = []
        
        # 1. Validate Confidence Bounds
        if not (0.0 <= response.confidence <= 1.0):
            errors.append(f"Confidence score {response.confidence} is out of bounds [0.0, 1.0]")
            
        # 2. Validate Recommendation/Action Logic
        valid_recommendations = ["BUY", "SELL", "HOLD", "OBSERVE"]
        rec = response.recommendation.upper()
        if rec not in valid_recommendations:
            errors.append(f"Invalid recommendation '{rec}'. Must be one of {valid_recommendations}")
            
        # 3. Validate Entry/StopLoss logic based on action
        if rec in ["BUY", "SELL"]:
            if response.entry is None:
                errors.append(f"Recommendation is {rec} but no entry was provided")
            if response.stop_loss is None:
                errors.append(f"Recommendation is {rec} but no stop_loss was provided")
            
            # Mathematical validation of direction
            if rec == "BUY" and response.entry and response.stop_loss:
                if response.stop_loss >= response.entry:
                    errors.append("Invalid BUY setup: stop_loss must be below entry")
            elif rec == "SELL" and response.entry and response.stop_loss:
                if response.stop_loss <= response.entry:
                    errors.append("Invalid SELL setup: stop_loss must be above entry")
                    
        return len(errors) == 0, errors
