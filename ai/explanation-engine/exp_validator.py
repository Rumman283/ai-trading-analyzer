class ExplanationValidator:
    def validate(self, decision_json):
        if not decision_json or "decision" not in decision_json:
            return False
        return True
