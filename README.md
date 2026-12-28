# tokenroll

**tokenroll** retrieves source material and rolls it into a structured data object of words and ideas. It is designed as a reusable language-material engine for creative, research, and other applications.

A `.roller` file describes where material comes from and how it should be processed. The same configuration can be reused with different scopes or by other applications.

```text
source → retrieve → extract ideas → tokenize → syllabicate → TokenRoll
```

The initial release supports local UTF-8 text files and simple web-page retrieval. It uses only the Python standard library.

## Install

Python 3.11 or newer:

```bash
git clone https://github.com/jmcausey/tokenroll.git
cd tokenroll
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Run a roller

```bash
tokenroll examples/news_sample.roller
tokenroll examples/news_sample.roller --token-scope 21
tokenroll examples/news_sample.roller --syllable-scope 19
tokenroll examples/news_sample.roller --format json --output pool.json
```

A roller file uses TOML syntax and the `.roller` extension:

```toml
[roll]
name = "news-headlines"
token_scope = 21
min_token_length = 2

[source]
type = "text"
location = "news.txt"
```

For a web page, use `type = "url"` and provide an HTTP or HTTPS URL. The web adapter extracts readable page text; it is not a browser and does not execute JavaScript.

A URL roller can isolate a section by naming it and supplying literal text markers. This keeps site-specific page boundaries in the roller file rather than hardcoding them into TokenRoll:

```toml
[source]
type = "url"
location = "https://example.com/article"
section = "article-body"
start_after = "Article begins"
stop_before = "Related articles"
```

Both markers are matched case-insensitively after page text is normalized. If either marker is missing, loading fails with a descriptive error instead of silently rolling the whole page.

## Output object

A `TokenRoll` contains:

- **ideas** — sentence-sized ideas extracted from the source, with their tokens and source reference.
- **tokens** — normalized unique words, frequency, estimated syllable count, and the ideas in which they occur.
- **syllable_count** — the sum of syllable estimates across the selected token list.
- **sources** and **metadata** — provenance and processing settings.

Counts and syllables are estimates. The initial syllable counter is lightweight and English-oriented; it is not a pronunciation dictionary.

## Scopes

- `token_scope` limits the number of unique token records returned, ranked by frequency.
- `syllable_scope` limits the cumulative estimated syllables of returned token records. A token is not split to fit the remaining budget.

These are pool-sizing controls, not poem-meter instructions. A downstream generator can use the returned tokens and syllable metadata to build a 5-7-5, 5-7-7, or other form.

## Roller files

Roller files are declarative TOML configuration, not executable Python. They describe a source and processing options without requiring users to write a scraper.

Supported source types:

- `text`: local UTF-8 text file.
- `url`: HTTP(S) page retrieval and HTML text extraction.

The format is deliberately small for now. Future adapters can add RSS, APIs, structured datasets, and multi-source rollers without changing the output data contract.

## Python API

```python
from tokenroll import load_roller

pool = load_roller("examples/news_sample.roller")
print(pool.to_dict())
```

Or construct a roll programmatically:

```python
from tokenroll import TokenRoller

pool = TokenRoller().roll_text(
    "Rain covers the window. The river rises.",
    name="weather-notes",
    token_scope=12,
)
```

## Design principles

1. tokenroll retrieves and interprets material; it does not compose poetry.
2. Every source adapter returns the same `TokenRoll` data contract.
3. Ideas and tokens remain connected, preserving context.
4. Scope limits are explicit and reproducible.
5. Source provenance is retained.
6. Processing is declarative through roller files; configuration never executes arbitrary code.
