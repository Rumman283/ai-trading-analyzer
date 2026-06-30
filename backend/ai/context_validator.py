import logging
from pydantic import ValidationError
from typing import Dict, Any, Tuple
from context_schema import AIContext, AIFlags

class ContextValidator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def validate_and_build(self, payload: Dict[str, Any]) -> AIContext:
        """
        Validates the incoming payload against AIContext schema.
        Instead of throwing exceptions, it collects errors and appends them
        to the ai_flags.errors array, ensuring the pipeline never halts.
        """
        errors = []
        try:
            # Try to build the full model
            context = AIContext(**payload)
            return context
        except ValidationError as e:
            # Collect errors safely
            for err in e.errors():
                loc = ".".join(str(l) for l in err.get("loc", []))
                msg = err.get("msg", "Unknown error")
                errors.append(f"Validation error at {loc}: {msg}")
            self.logger.warning(f"AI Context Validation collected {len(errors)} errors.")
            
            # Since validation failed on some fields, we can fallback to building
            # a model with only the valid fields by filtering out bad ones, or 
            # we build a default context and merge what we can. 
            # For simplicity in this non-blocking engine, we inject errors into ai_flags.
            
            # Attempt a partial build by ignoring failed fields (if possible) 
            # or just start with a default context and override what works.
            # We'll just start with default context and update with valid parts.
            safe_payload = self._filter_invalid_fields(payload, e.errors())
            
            if 'ai_flags' not in safe_payload:
                safe_payload['ai_flags'] = {}
            if 'errors' not in safe_payload['ai_flags']:
                safe_payload['ai_flags']['errors'] = []
                
            safe_payload['ai_flags']['errors'].extend(errors)
            
            try:
                return AIContext(**safe_payload)
            except Exception as nested_e:
                self.logger.error(f"Fatal error during safe payload build: {nested_e}")
                # Ultimate fallback
                fallback = AIContext()
                fallback_dict = fallback.model_dump()
                fallback_dict['ai_flags']['errors'] = errors + ["Fallback context generated due to severe validation failure."]
                return AIContext(**fallback_dict)

    def _filter_invalid_fields(self, payload: Dict[str, Any], errors: list) -> Dict[str, Any]:
        safe = payload.copy()
        for err in errors:
            loc = err.get("loc", [])
            # Naive approach: remove the top-level field that failed
            if len(loc) > 0:
                top_level = loc[0]
                if top_level in safe:
                    del safe[top_level]
        return safe
