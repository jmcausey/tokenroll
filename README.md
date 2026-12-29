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

## Reusable requests

A request-definition `.roller` declares a retrieval operation once. Any number of consumer `.roller` files can reference its name. Supply the request definition and all consumers in one CLI invocation; TokenRoll fetches the request once and shares the normalized response with every consumer.

Request definition:

```toml
[request]
name = "poetry-com-random"
type = "url"
location = "https://www.poetry.com/random.php"
```

Consumer roller:

```toml
[roll]
name = "poem"

[source]
type = "request"
name = "poetry-com-random"
section = "poem"
start_after = "poem begins"
stop_before = "comments begin"
```

Run as many consumers as needed:

```bash
tokenroll examples/poetry_com_request.roller \
  examples/poetry_com_poem.roller \
  examples/poetry_com_comments.roller
```

The shared request is fetched once per invocation, and its final URL after redirects is retained in each consumer's `TokenRoll.url`. The `sources` list continues to identify the source reference, including a section fragment when applicable. Request definitions are reusable across any number of consumer rollers supplied in the same invocation. A request definition does not itself produce a TokenRoll.

For a standalone URL source, continue using `type = "url"`; it retrieves independently. Request definitions currently support URL retrieval.

## Generate a request project

Create a new folder containing a shared request definition, a starter consumer, and a short README:

```bash
tokenroll init poetry-com --url https://www.poetry.com/random.php
```

This creates:

```text
poetry-com/
├── request.roller
├── source.roller
└── README.md
```

The starter consumer retrieves the complete normalized page. Copy it to make additional consumers, then add section markers when you want to extract particular parts of the page. The generator will not overwrite an existing folder.

## Output object

A `TokenRoll` contains:

- **ideas** — sentence-sized ideas extracted from the source, with their tokens and source reference.
- **tokens** — normalized unique words, frequency, estimated syllable count, and the ideas in which they occur.
- **url** — the final URL of a fetched web page after redirects; `None` for non-URL sources.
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
- `url`: independent HTTP(S) page retrieval and HTML text extraction.
- `request`: consume a named shared request defined by another supplied `.roller` file.

The format is deliberately small for now. Future adapters can add RSS, APIs, structured datasets, and multi-source rollers without changing the output data contract.

## Python API

```python
from tokenroll import load_roller, load_rollers

pool = load_roller("examples/news_sample.roller")
poetry_pools = load_rollers([
    "examples/poetry_com_request.roller",
    "examples/poetry_com_poem.roller",
    "examples/poetry_com_comments.roller",
])
print(pool.url)
```

Or construct a roll programmatically:

```python
from tokenroll import TokenRoller

pool = TokenRoller().roll_text(
    "Rain covers the window. The river rises.",
    name="weather-notes",
    url="https://example.com/field-notes",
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
