# Re-exported from premium_discount for architectural compliance
from premium_discount import PremiumDiscount

class EquilibriumCalculator:
    def get_equilibrium(self, recent_high, recent_low):
        pd = PremiumDiscount()
        res = pd.calculate(recent_high, recent_high, recent_low)
        return res['equilibrium']
