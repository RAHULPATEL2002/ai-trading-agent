"""Helper tools for LLM agent."""

import json
from typing import Dict, Optional
import re


def parse_llm_response(response_text: str) -> Optional[Dict]:
    """Parse LLM response into structured action.

    Extracts JSON from response, validates keys.

    Args:
        response_text: Raw LLM response

    Returns:
        Dict with keys: action, confidence, rationale, or None if parsing fails
    """
    try:
        # Try to extract JSON from response
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if not json_match:
            return None

        json_str = json_match.group(0)
        parsed = json.loads(json_str)

        # Validate required keys
        if not all(k in parsed for k in ["action", "confidence", "rationale"]):
            return None

        # Validate action
        action = str(parsed["action"]).upper()
        if action not in ["BUY", "SELL", "HOLD"]:
            return None

        # Validate confidence
        try:
            confidence = float(parsed["confidence"])
            confidence = max(0.0, min(1.0, confidence))  # Clip to [0, 1]
        except (ValueError, TypeError):
            return None

        # Validate rationale
        rationale = str(parsed.get("rationale", ""))[:100]

        return {
            "action": action,
            "confidence": confidence,
            "rationale": rationale,
        }
    except Exception as e:
        return None


def should_execute_action(action: str, confidence: float, threshold: float = 0.6) -> bool:
    """Determine if action should be executed based on confidence.

    Args:
        action: BUY, SELL, or HOLD
        confidence: Confidence value [0, 1]
        threshold: Minimum confidence threshold (default 0.6)

    Returns:
        True if action should be executed
    """
    if action == "HOLD":
        return True  # Always execute HOLD

    return confidence >= threshold


def build_llm_request_body(system_prompt: str, user_prompt: str, temperature: float = 0.0) -> Dict:
    """Build a generic LLM request body (OpenAI compatible).

    Args:
        system_prompt: System prompt
        user_prompt: User message
        temperature: Sampling temperature (0 = deterministic)

    Returns:
        Request dict suitable for OpenAI API
    """
    return {
        "model": "gpt-3.5-turbo",  # Default, can be overridden by client
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": 200,
    }
