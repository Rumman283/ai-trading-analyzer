class PremiumDiscount:
    def calculate(self, current_price, recent_high, recent_low):
        if not recent_high or not recent_low or recent_high <= recent_low:
            return {"premium": False, "discount": False, "equilibrium": 0}
            
        range_size = recent_high - recent_low
        equilibrium = recent_low + (range_size * 0.5)
        
        # Premium: Top 50% of the range (Good for selling)
        # Discount: Bottom 50% of the range (Good for buying)
        
        return {
            "premium": current_price > equilibrium,
            "discount": current_price < equilibrium,
            "equilibrium": equilibrium
        }
