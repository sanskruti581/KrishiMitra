from __future__ import annotations


SUPPORTED_LANGUAGES = ("mr", "hi", "en")


def normalize_language_code(language: str | None, default: str = "en") -> str:
    if not language:
        return default

    normalized = language.strip().lower().replace("_", "-")
    primary = normalized.split("-", maxsplit=1)[0]
    if primary in SUPPORTED_LANGUAGES:
        return primary
    return default


def pick_preferred_language(*languages: str | None, default: str = "en") -> str:
    for language in languages:
        normalized = normalize_language_code(language, default="")
        if normalized:
            return normalized
    return default
