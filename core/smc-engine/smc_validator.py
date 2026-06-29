class SMCValidator:
    def validate_setup(self, fvgs, order_blocks, sweeps):
        # A valid SMC setup ideally has a Liquidity Sweep followed by a Displacement creating an FVG + OB.
        is_valid = False
        if len(sweeps) > 0 and (len(fvgs) > 0 or len(order_blocks) > 0):
            is_valid = True
        return is_valid
