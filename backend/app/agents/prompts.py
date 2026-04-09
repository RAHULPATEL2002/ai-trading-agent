"""Prompt templates for LLM trading agent."""


SYSTEM_PROMPT = """You are an expert algorithmic trading assistant.
Your role is to analyze market conditions and recommend trading actions.
You must respond in strict JSON format with keys: action, confidence, rationale.

Rules:
- action: one of BUY, SELL, or HOLD
- confidence: a number between 0 and 1
- rationale: a brief explanation (max 100 chars)

Be conservative. Only recommend BUY/SELL if you have high confidence in the signal.
Otherwise recommend HOLD."""


def build_market_context_prompt(
    symbol: str,
    recent_returns: list,
    current_position: float,
    current_equity: float,
    peak_equity: float,
    last_action: str,
) -> str:
    """Build a market context prompt for the LLM.

    Args:
        symbol: Trading symbol
        recent_returns: Last 5 returns as percentages
        current_position: Current position size
        current_equity: Current portfolio equity
        peak_equity: Peak equity reached
        last_action: Last action taken (BUY/SELL/HOLD)

    Returns:
        Formatted prompt string
    """
    drawdown = ((current_equity - peak_equity) / peak_equity * 100) if peak_equity > 0 else 0

    prompt = f"""Current Market Context:
Symbol: {symbol}
Recent Returns (last 5 candles): {[f"{r:.2f}%" for r in recent_returns]}
Current Position: {current_position} units
Current Equity: ${current_equity:.2f}
Peak Equity: ${peak_equity:.2f}
Current Drawdown: {drawdown:.2f}%
Last Action: {last_action}

Analyze this context and recommend an action (BUY, SELL, or HOLD).
Respond ONLY with valid JSON: {{"action": "...", "confidence": ..., "rationale": "..."}}
"""
    return prompt


def build_decision_prompt(symbol: str, context_str: str) -> str:
    """Build final decision prompt.

    Args:
        symbol: Trading symbol
        context_str: Market context from build_market_context_prompt

    Returns:
        Formatted prompt
    """
    return f"""For symbol {symbol}, based on the following context:

{context_str}

What is your trading recommendation? Respond with JSON only."""
