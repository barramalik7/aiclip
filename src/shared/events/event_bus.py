"""
AI Viral Clipper - Thread-Safe EventBus
For real-time progress updates without blocking the Streamlit UI.
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from queue import Queue
from typing import Callable, Dict, List, Any
from threading import Lock


class EventType(Enum):
    """Pipeline event types."""
    STAGE_START = "stage_start"
    STAGE_PROGRESS = "stage_progress"
    STAGE_COMPLETE = "stage_complete"
    STAGE_ERROR = "stage_error"
    PIPELINE_START = "pipeline_start"
    PIPELINE_COMPLETE = "pipeline_complete"


@dataclass
class Event:
    """Immutable event object."""
    type: EventType
    stage: str
    message: str
    progress: float = 0.0  # 0.0 to 1.0
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


class EventBus:
    """
    Thread-safe event bus for pipeline progress tracking.
    
    Usage:
        bus = EventBus()
        bus.subscribe(EventType.STAGE_START, my_handler)
        bus.emit(EventType.STAGE_START, "download", "Fetching video...")
    """
    
    def __init__(self):
        self._subscribers: Dict[EventType, List[Callable[[Event], None]]] = {}
        self._queue: Queue[Event] = Queue()
        self._lock = Lock()
        self._history: List[Event] = []
    
    def subscribe(self, event_type: EventType, handler: Callable[[Event], None]) -> None:
        """Register a handler for an event type."""
        with self._lock:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = []
            self._subscribers[event_type].append(handler)
    
    def emit(
        self,
        event_type: EventType,
        stage: str,
        message: str,
        progress: float = 0.0,
        data: Dict[str, Any] | None = None
    ) -> None:
        """Emit an event to all subscribers."""
        event = Event(
            type=event_type,
            stage=stage,
            message=message,
            progress=progress,
            data=data or {}
        )
        
        with self._lock:
            self._history.append(event)
            self._queue.put(event)
            
            handlers = self._subscribers.get(event_type, [])
            for handler in handlers:
                try:
                    handler(event)
                except Exception as e:
                    # Log but don't crash on handler errors
                    print(f"EventBus handler error: {e}")
    
    def get_history(self) -> List[Event]:
        """Get all emitted events."""
        with self._lock:
            return self._history.copy()
    
    def clear_history(self) -> None:
        """Clear event history."""
        with self._lock:
            self._history.clear()


# Global singleton
event_bus = EventBus()
