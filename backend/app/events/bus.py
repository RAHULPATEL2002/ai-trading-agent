from typing import Callable, List, Dict
from app.events.base import Event


class EventBus:
    """Synchronous, in-process event dispatcher.

    Subscribers register callbacks for event types.
    Events are processed in strict order.
    """

    def __init__(self):
        self.subscribers: Dict[str, List[Callable]] = {}
        self.event_log: List[Event] = []

    def subscribe(self, event_type: str, callback: Callable):
        """Register a subscriber for an event type.

        Args:
            event_type: Event type string (e.g., "market", "order")
            callback: Async function(event) or sync function(event)
        """
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []
        self.subscribers[event_type].append(callback)

    def subscribe_all(self, callback: Callable):
        """Register a subscriber for all events."""
        if "*" not in self.subscribers:
            self.subscribers["*"] = []
        self.subscribers["*"].append(callback)

    async def emit(self, event: Event) -> List:
        """Emit an event and call all subscribers (in order).

        Subscribers are called synchronously in registration order.
        Returns list of results from subscribers.

        Args:
            event: Event to emit

        Returns:
            List of subscriber results
        """
        self.event_log.append(event)

        results = []

        # Call subscribers for specific event type
        if event.event_type in self.subscribers:
            for callback in self.subscribers[event.event_type]:
                result = await callback(event) if hasattr(callback, "__call__") else None
                results.append(result)

        # Call wildcard subscribers
        if "*" in self.subscribers:
            for callback in self.subscribers["*"]:
                result = await callback(event) if hasattr(callback, "__call__") else None
                results.append(result)

        return results

    def get_event_log(self) -> List[Event]:
        """Return all emitted events in order."""
        return self.event_log

    def clear(self):
        """Clear subscribers and event log."""
        self.subscribers.clear()
        self.event_log.clear()
