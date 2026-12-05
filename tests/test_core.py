import pytest

from grok_translate.core import Translator, detect_language, protect_terms, resolve_language, restore_terms


class Fake:
    def __init__(self, reply):
        self.reply, self.prompt = reply, None

    def ask(self, prompt, **kw):
        self.prompt = prompt
        return self.reply


@pytest.mark.parametrize("text,lang", [
    ("Hello, this is the best rocket in the world", "en"),
    ("¿Dónde está la estación? Es muy lejos", "es"),
    ("Je suis très content avec la voiture", "fr"),
    ("Das ist nicht mein Auto und ich bin sehr müde", "de"),
    ("ロケットが打ち上げられた", "ja"),
    ("12345", "en"),
])
def test_detect(text, lang):
    assert detect_language(text) == lang


def test_resolve_language():
    assert resolve_language("Spanish") == "es"
    assert resolve_language("FR") == "fr"
    with pytest.raises(ValueError):
        resolve_language("Klingon")


def test_protect_and_restore_roundtrip():
    t, m = protect_terms("I love SpaceX and Grok", ["SpaceX", "Grok"])
    assert "SpaceX" not in t and "__T" in t
    assert restore_terms(t, m) == "I love SpaceX and Grok"


def test_english_defaults_to_spanish_and_keeps_brands():
    f = Fake("Me encanta __T0__")
    lang, out = Translator(f, glossary=["Tesla"], default_target="es").translate("I love Tesla")
    assert lang == "es" and out == "Me encanta Tesla"
    assert "Spanish" in f.prompt and "Tesla" not in f.prompt.split("\n\n", 1)[1]


def test_non_english_defaults_to_english():
    lang, _ = Translator(Fake("x")).translate("Hola, ¿cómo estás? Es un día muy bonito")
    assert lang == "en"


def test_explicit_target_by_name():
    f = Fake("x")
    assert Translator(f).translate("hello", "Japanese")[0] == "ja"


def test_invalid_tone():
    with pytest.raises(ValueError):
        Translator(Fake("x"), tone="angry").translate("hi")
