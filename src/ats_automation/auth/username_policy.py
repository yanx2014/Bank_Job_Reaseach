from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class UsernamePolicy:
    base: str = "yannebrou"
    suffix: str = "_"
    fallback_attempts: int = 3

    def candidates(self) -> tuple[str, ...]:
        if not self.base or any(character.isspace() for character in self.base):
            raise ValueError("username base must be non-empty and contain no spaces")
        if self.suffix != "_":
            raise ValueError("only the approved underscore fallback is allowed")
        if self.fallback_attempts < 0 or self.fallback_attempts > 3:
            raise ValueError("username fallback attempts must be between 0 and 3")
        return tuple(
            self.base + (self.suffix * attempt)
            for attempt in range(self.fallback_attempts + 1)
        )
