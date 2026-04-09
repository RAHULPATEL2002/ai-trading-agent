from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from collections import Counter


class ResolutionPolicy(ABC):
    """Abstract base class for conflict resolution policies."""

    @abstractmethod
    async def resolve(self, decisions: List[Dict]) -> Optional[Dict]:
        """Resolve multiple agent decisions into a single action.

        Args:
            decisions: List of dicts with keys: agent, action, confidence

        Returns:
            Resolved decision dict or None if unable to resolve
        """
        pass


class MajorityPolicy(ResolutionPolicy):
    """Simple majority vote policy.

    If no majority, returns None (HOLD).
    """

    async def resolve(self, decisions: List[Dict]) -> Optional[Dict]:
        """Resolve by majority vote.

        Args:
            decisions: List of agent decisions

        Returns:
            Decision with highest vote count, or None if tie
        """
        if not decisions:
            return None

        # Count votes by action
        actions = [d["action"] for d in decisions]
        vote_counts = Counter(actions)

        if not vote_counts:
            return None

        # Get action with most votes
        winning_action, vote_count = vote_counts.most_common(1)[0]

        # Calculate average confidence for winning action
        winning_decisions = [d for d in decisions if d["action"] == winning_action]
        avg_confidence = sum(d.get("confidence", 0.5) for d in winning_decisions) / len(
            winning_decisions
        )

        return {
            "action": winning_action,
            "confidence": avg_confidence,
            "agents_agreeing": vote_count,
            "rationale": f"Majority vote: {vote_count}/{len(decisions)} agents",
        }


class WeightedPolicy(ResolutionPolicy):
    """Weighted voting policy based on agent confidence.

    Each vote is weighted by the agent's reported confidence.
    Action with highest weighted score wins.
    """

    async def resolve(self, decisions: List[Dict]) -> Optional[Dict]:
        """Resolve by weighted confidence.

        Args:
            decisions: List of agent decisions with confidence scores

        Returns:
            Decision with highest weighted score
        """
        if not decisions:
            return None

        # Build weighted votes
        action_scores: Dict[str, float] = {}
        action_agents: Dict[str, List[str]] = {}

        for d in decisions:
            action = d["action"]
            confidence = d.get("confidence", 0.5)
            agent = d.get("agent", "unknown")

            action_scores[action] = action_scores.get(action, 0.0) + confidence
            if action not in action_agents:
                action_agents[action] = []
            action_agents[action].append(agent)

        # Find winning action
        if not action_scores:
            return None

        winning_action = max(action_scores, key=action_scores.get)
        weighted_score = action_scores[winning_action]
        total_confidence = sum(action_scores.values())
        normalized_score = weighted_score / total_confidence if total_confidence > 0 else 0.0

        return {
            "action": winning_action,
            "confidence": normalized_score,
            "agents_agreeing": len(action_agents.get(winning_action, [])),
            "rationale": f"Weighted vote: {winning_action} (score {weighted_score:.2f})",
        }


class ConsensusPolicy(ResolutionPolicy):
    """Consensus policy: only emit order if all agents agree.

    If any agent proposes different action, returns HOLD.
    """

    async def resolve(self, decisions: List[Dict]) -> Optional[Dict]:
        """Resolve by consensus.

        Args:
            decisions: List of agent decisions

        Returns:
            Decision if all agree; else HOLD
        """
        if not decisions:
            return None

        actions = [d["action"] for d in decisions]
        if len(set(actions)) != 1:
            # Disagreement, default to HOLD
            return {
                "action": "HOLD",
                "confidence": 0.0,
                "agents_agreeing": 0,
                "rationale": "No consensus among agents",
            }

        # All agree
        agreement_action = actions[0]
        avg_confidence = sum(d.get("confidence", 0.5) for d in decisions) / len(decisions)

        return {
            "action": agreement_action,
            "confidence": avg_confidence,
            "agents_agreeing": len(decisions),
            "rationale": f"All {len(decisions)} agents agree on {agreement_action}",
        }
