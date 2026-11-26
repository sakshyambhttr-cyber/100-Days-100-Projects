"""Lightweight sectioned INI configuration parser with typed getters."""

from __future__ import annotations


class ConfigDocument:
    """Holds parsed configuration sections and provides typed accessors."""

    def __init__(self, sections: dict[str, dict[str, str]]) -> None:
        self._sections = sections

    @classmethod
    def parse(cls, text: str) -> "ConfigDocument":
        sections: dict[str, dict[str, str]] = {"default": {}}
        current = "default"
        for line_no, raw_line in enumerate(text.splitlines(), start=1):
            line = raw_line.strip()
            if not line or line.startswith(("#", ";")):
                continue
            if line.startswith("[") and line.endswith("]"):
                current = line[1:-1].strip()
                sections.setdefault(current, {})
            elif "=" in line:
                key, value = line.split("=", 1)
                sections[current][key.strip()] = value.strip()
            else:
                raise ValueError(f"malformed config line {line_no}: {raw_line!r}")
        return cls(sections)

    def get(self, section: str, key: str, default: str | None = None) -> str | None:
        return self._sections.get(section, {}).get(key, default)

    def get_int(self, section: str, key: str, default: int | None = None) -> int | None:
        raw = self.get(section, key)
        return int(raw) if raw is not None else default

    def get_bool(self, section: str, key: str, default: bool | None = None) -> bool | None:
        raw = self.get(section, key)
        if raw is None:
            return default
        lowered = raw.lower()
        if lowered in {"1", "true", "yes", "on"}:
            return True
        if lowered in {"0", "false", "no", "off"}:
            return False
        raise ValueError(f"invalid boolean value: {raw!r}")
