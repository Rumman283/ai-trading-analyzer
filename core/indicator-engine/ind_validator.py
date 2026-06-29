class IndicatorValidator:
    def validate(self, close_prices):
        # A safety check to ensure we have enough data to calculate the minimum required indicators (e.g., RSI 14)
        if not close_prices or len(close_prices) < 15:
            return False
        return True
