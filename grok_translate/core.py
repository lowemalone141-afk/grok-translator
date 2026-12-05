"""Multilingual translation with Grok, plus offline language detection and brand-name protection."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from .grok import GrokClient

LANGUAGES = {
    "en": "English", "es": "Spanish", "fr": "French", "de": "German", "pt": "Portuguese", "it": "Italian",
    "nl": "Dutch", "sv": "Swedish", "ja": "Japanese", "zh": "Chinese", "ko": "Korean", "hi": "Hindi", "ar": "Arabic",
}

# Small stopword sets for offline detection of common Latin-script languages
STOPWORDS = {
    "en": {"the", "and", "is", "are", "to", "of", "in", "that", "it", "for", "with", "you", "this", "on", "was", "i"},
    "es": {"el", "la", "los", "las", "y", "es", "en", "que", "de", "un", "una", "por", "para", "con", "muy", "yo"},
    "fr": {"le", "la", "les", "et", "est", "un", "une", "des", "que", "pour", "avec", "je", "vous", "pas", "très"},
    "de": {"der", "die", "das", "und", "ist", "ein", "eine", "nicht", "ich", "mit", "für", "auf", "sehr", "zu"},
    "pt": {"o", "os", "as", "e", "é", "um", "uma", "não", "que", "com", "para", "muito", "eu", "você", "em"},
    "it": {"il", "lo", "gli", "e", "è", "un", "una", "non", "che", "con", "per", "molto", "io", "sono"},
}
SCRIPTS = [("ja", r"[\u3040-\u30ff]"), ("ko", r"[\uac00-\ud7af]"), ("zh", r"[\u4e00-\u9fff]"),
           ("ar", r"[\u0600-\u06ff]"), ("hi", r"[\u0900-\u097f]")]
TONES = {"neutral", "formal", "casual"}
DEFAULT_BRANDS = ["Tesla", "SpaceX", "xAI", "Grok", "Starship", "Starlink", "Cybertruck", "Falcon 9"]


def detect_language(text: str) -> str:
    """Best-effort offline detection. Returns an ISO 639-1 code (default 'en')."""
    for code, pattern in SCRIPTS:
        if re.search(pattern, text):
            return code
    words = re.findall(r"[a-zà-ÿ]+", text.lower())
    scores = {lang: sum(w in sw for w in words) for lang, sw in STOPWORDS.items()}
    if re.search(r"[ñ¿¡]", text.lower()):
        scores["es"] += 2
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "en"


def resolve_language(lang: str) -> str:
    """Accept 'es', 'Spanish' or 'spanish'; return the code."""
    low = lang.strip().lower()
    if low in LANGUAGES:
        return low
    for code, name in LANGUAGES.items():
        if name.lower() == low:
            return code
    raise ValueError(f"unknown language {lang!r}; use one of {', '.join(sorted(LANGUAGES))}")


def protect_terms(text: str, glossary: list[str]) -> tuple[str, dict[str, str]]:
    """Replace brand/product names with placeholders so they are never translated."""
    mapping: dict[str, str] = {}
    for i, term in enumerate(sorted(glossary, key=len, reverse=True)):
        token = f"__T{i}__"
        pattern = re.compile(r"\b" + re.escape(term) + r"\b", re.IGNORECASE)
        if pattern.search(text):
            mapping[token] = term
            text = pattern.sub(token, text)
    return text, mapping


def restore_terms(text: str, mapping: dict[str, str]) -> str:
    for token, term in mapping.items():
        text = text.replace(token, term)
    return text


@dataclass
class Translator:
    client: GrokClient
    tone: str = "neutral"
    glossary: list[str] = field(default_factory=lambda: list(DEFAULT_BRANDS))
    default_target: str = field(default_factory=lambda: os.environ.get("GROK_TRANSLATE_DEFAULT", "es"))

    def pick_target(self, source: str) -> str:
        """English input -> default target (Spanish unless configured); anything else -> English."""
        return resolve_language(self.default_target) if source == "en" else "en"

    def translate(self, text: str, target: str | None = None) -> tuple[str, str]:
        """Translate text. Returns (target_code, translation)."""
        if self.tone not in TONES:
            raise ValueError(f"tone must be one of {sorted(TONES)}")
        source = detect_language(text)
        target = resolve_language(target) if target else self.pick_target(source)
        protected, mapping = protect_terms(text, self.glossary)
        prompt = (f"Translate the following text into {LANGUAGES[target]} with a {self.tone} tone. "
                  "Keep tokens like __T0__ exactly unchanged. Return only the translation.\n\n" + protected)
        out = self.client.ask(prompt, system="You are a professional translator who preserves meaning and style.",
                              temperature=0.2)
        return target, restore_terms(out.strip(), mapping)
