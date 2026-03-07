"""Value objects del dominio User."""
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Email:
    """Email validado; valor inmutable."""

    value: str

    def __post_init__(self) -> None:
        if not self.value or "@" not in self.value:
            raise ValueError("Invalid email format")
        if not re.match(r"[^@]+@[^@]+\.[^@]+", self.value.strip()):
            raise ValueError("Invalid email format")
        object.__setattr__(self, "value", self.value.strip().lower())

    def __str__(self) -> str:
        return self.value
