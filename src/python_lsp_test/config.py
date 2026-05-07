"""Configuration pour le client HTTP."""
import dataclasses
from typing import Optional


@dataclasses.dataclass(frozen=True)
class RetryConfig:
    """Configuration du mécanisme de retry."""

    max_retries: int = 3
    backoff_factor: float = 0.5
    status_forcelist: tuple[int, ...] = (429, 500, 502, 503, 504)
    allowed_methods: tuple[str, ...] = ("GET", "HEAD", "OPTIONS")

    def __post_init__(self):
        if self.max_retries < 0:
            raise ValueError("max_retries doit être >= 0")


@dataclasses.dataclass(frozen=True)
class TimeoutConfig:
    """Configuration des timeouts."""

    connect: float = 5.0
    read: float = 30.0
    write: float = 10.0
    pool: Optional[float] = None
