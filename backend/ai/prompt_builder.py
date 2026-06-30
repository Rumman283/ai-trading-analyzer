from .context_schema import AIContext

class PromptBuilder:
    """
    Constructs specific LLM prompts based on the validated AI Context.
    Does NOT interact with any LLM API. Only prepares the text templates.
    """
    
    def build_system_context(self, context: AIContext) -> str:
        return (
            "You are an Institutional AI Trading Analyst.\\n"
            f"Current Market: {context.metadata.symbol} on {context.metadata.timeframe} timeframe.\\n"
            f"Your reasoning must strictly rely on Smart Money Concepts (SMC) and Market Structure.\\n"
            "Do not hallucinate indicators or price action outside of the provided context."
        )

    def build_technical_context(self, context: AIContext) -> str:
        ms = context.market_structure
        smc = context.smc
        ind = context.indicators
        return (
            f"[Technical Context]\\n"
            f"Trend: {ms.trend}\\n"
            f"Recent BOS: {len(ms.bos)} detected.\\n"
            f"Recent CHOCH: {len(ms.choch)} detected.\\n"
            f"Order Blocks: {len(smc.order_blocks)} active.\\n"
            f"Fair Value Gaps: {len(smc.fair_value_gaps)} unmitigated.\\n"
            f"RSI: {ind.rsi.get('rsi_14', 'N/A')}\\n"
            f"MACD: {ind.macd.get('histogram', 'N/A')}"
        )

    def build_market_narrative(self, context: AIContext) -> str:
        trend = context.market_structure.trend
        decision = context.decision.signal
        conf = context.confidence_scores.overall_confidence
        return (
            f"[Market Narrative]\\n"
            f"The market is currently in a {trend} phase. "
            f"Algorithmic decision engine suggests {decision} with {conf}% confidence. "
            f"Analyze the technical context to confirm or reject this bias."
        )

    def build_compact_prompt(self, context: AIContext) -> str:
        return f"Sym:{context.metadata.symbol}|TF:{context.metadata.timeframe}|Trnd:{context.market_structure.trend}|Sig:{context.decision.signal}"
