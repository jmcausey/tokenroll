# tokenroll

**tokenroll** is a small, reusable Python module for retrieving source material and rolling it into a structured data object of words and ideas.

A `.roll` file (a *troll file*) describes where material comes from and how it should be processed. The same roll can be reused with different scopes or by other applications.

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

## Run a roll

```bash
tokenroll examples/news_sample.roll
tokenroll examples/news_sample.roll --token-scope 21
tokenroll examples/news_sample.roll --syllable-scope 19
tokenroll examples/news_sample.roll --format json --output pool.json
```

A roll file is TOML syntax with the `.roll` extension:

```toml
[roll]
name = "news-headlines"
token_scope = 21
min_token_length = 2

[source]
type = "text"
location = "news.txt"
```

For a web page, use `type = "url"` and provide an HTTP or HTTPS URL. The first web adapter extracts readable page text; it is not a browser and does not execute JavaScript.

## Output object

A `TokenRoll` contains:

- **ideas** — sentence-sized ideas extracted from the source, with their tokens and source reference.
- **tokens** — normalized unique words, frequency, estimated syllable count, and the ideas in which they occur.
- **syllable_count** — the sum of syllable estimates across the selected token list.
- **sources** and **metadata** — provenance and processing settings.

Example shape:

```json
{
  "name": "news-headlines",
  "ideas": [
    {
      "text": "A cold front moves across the valley.",
      "tokens": ["cold", "front", "moves", "across", "valley"]
    }
  ],
  "tokens": [
    {"text": "valley", "count": 1, "syllables": 2}
  ],
  "syllable_count": 2
}
```

Counts and syllables are estimates. The initial syllable counter is intentionally lightweight and English-oriented; it should not be treated as a pronunciation dictionary.

## Scopes

- `token_scope` limits the number of unique token records returned, ranked by frequency.
- `syllable_scope` limits the cumulative estimated syllables of returned token records. A token is not split to fit the remaining budget.

These are pool-sizing controls, not poem-meter instructions. A downstream generator can use the returned tokens and syllable metadata to build a 5-7-5, 5-7-7, or other form.

## Troll files

Troll files are declarative configuration, not executable Python. They describe a source and processing options without requiring users to write a scraper.

Supported source types in this release:

- `text`: local UTF-8 text file.
- `url`: HTTP(S) page retrieval and HTML text extraction.

The format is deliberately small for now. Future adapters can add RSS, APIs, structured datasets, and multi-source rolls without changing the output data contract.

## Python API

```python
from tokenroll import load_roll

pool = load_roll("examples/news_sample.roll")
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
6. Processing is declarative through troll files; configuration never executes arbitrary code.
