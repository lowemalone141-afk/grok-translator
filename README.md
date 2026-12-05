# grok-translator

A fast **multilingual translator** powered by xAI Grok. It detects the input language offline, picks a sensible target automatically (English ⇄ Spanish by default, or any language you choose), and protects brand and product names like *Tesla*, *SpaceX*, *Starlink* and *Grok* so they are never translated.

## Features

- Translate into 13 languages: English, Spanish, French, German, Portuguese, Italian, Dutch, Swedish, Japanese, Chinese, Korean, Hindi, Arabic
- Offline language detection (stopwords plus script detection), no API call needed
- Smart default target: English → Spanish (configurable), anything else → English
- Brand-name protection with placeholders; add your own terms with `--keep`
- Tones: `neutral`, `formal`, `casual`
- Takes arguments or stdin

## Quick start

```bash
git clone https://github.com/lowemalone141-afk/grok-translator
cd grok-translator
export XAI_API_KEY="your-key"
python -m grok_translate "Starship is launching again this weekend!"          # -> Spanish
python -m grok_translate --to fr --tone casual "See you at the launch tomorrow"
python -m grok_translate "¿Cuándo sale el próximo Cybertruck?"               # -> English
python -m grok_translate --detect "Das ist nicht mein Auto"                   # -> de
```

## Example

```text
$ python -m grok_translate "I believe AI is the future, and Grok helps me build it."
[es] Creo que la IA es el futuro, y Grok me ayuda a construirlo.
```

## Configuration

| Variable | Default | Description |
|---|---|---|
| `XAI_API_KEY` | – | Your xAI API key from https://console.x.ai (required for Grok features) |
| `GROK_MODEL` | `grok-4` | Grok model to use |
| `XAI_BASE_URL` | `https://api.x.ai/v1` | API base URL |
| `GROK_TRANSLATE_DEFAULT` | `es` | Target language used when the input is English |

## Tests

```bash
pip install -r requirements.txt
pytest
```

All network/API calls are mocked in the tests, so no API key is needed.

## Roadmap

- [ ] Translate whole Markdown/HTML files while keeping formatting
- [ ] Glossary file (`--glossary terms.txt`)
- [ ] Subtitle (.srt) translation

## License

MIT © 2026 Lowe Malone
