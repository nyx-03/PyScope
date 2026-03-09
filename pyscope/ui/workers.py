from __future__ import annotations

from typing import Callable, Any
import inspect
from threading import Event

from PySide6.QtCore import QThread, Signal


class WorkerThread(QThread):
    progress = Signal(int, int, str)
    finished = Signal(object)
    failed = Signal(str)
    cancelled = Signal()

    def __init__(self, func: Callable[..., Any], *args, **kwargs) -> None:
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs
        self._cancel_event = Event()

    def cancel(self) -> None:
        self._cancel_event.set()

    def is_cancelled(self) -> bool:
        return self._cancel_event.is_set()

    def run(self) -> None:
        try:
            if self._accepts_cancelled():
                self.kwargs["cancelled"] = self._cancel_event
            result = self.func(*self.args, **self.kwargs)
            if self._cancel_event.is_set():
                self.cancelled.emit()
                return
            self.finished.emit(result)
        except Exception as exc:  # pragma: no cover
            self.failed.emit(str(exc))

    def _accepts_cancelled(self) -> bool:
        try:
            params = inspect.signature(self.func).parameters
        except (TypeError, ValueError):
            return False
        if "cancelled" in params:
            return True
        return any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
