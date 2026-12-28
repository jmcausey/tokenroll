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

## Example - poetry.com random
~/dev/tokenroll [main *]
± % tokenroll examples/poetry_com_poem.roller

ROLL: poetry-com-poem
IDEAS: 21
TOKENS: 105
SYLLABLES: 146

IDEAS
- 3 Some see a bloom, under emerald crowns, in shaded gloom.
- I see You.
- The Maples, five daint petals, warding their siblings and birds perching broad shoulders, some soft thing.
- They don't know...
- Thorns rest on your resolve, a wrinkled body moss keeps, where the snow and fast rain and the sun-ray sleeps.
- They don't know...
- You are pedestal, grounded, among dogwood and thistle, a gem: not simply one of them.
- Men, past loves in passing, and a white corsage to pin.
- They rest themselves on you.
- What a sin.
- They don't know...
- What takes no eye to know: you're sky for the Night Star, your bark is beautiful.
- No!
- They don't know...
- It’s moot.
- Some see soft shoots.
- Some, cut flowers for roots.
- But I see bark- the beautiful dark.
- I see You.
- About this poem A poem about inner beauty, looking beyond the surface.
- Originally written to an image prompt, a crowd of Night Star flowers growing over the dark roots of an oak tree in a dim-lit forest.

TOKENS
- the                count=7   syllables=1
- and                count=5   syllables=1
- know               count=5   syllables=1
- see                count=5   syllables=1
- they               count=5   syllables=1
- don't              count=4   syllables=1
- some               count=4   syllables=1
- you                count=4   syllables=1
- in                 count=3   syllables=1
- of                 count=3   syllables=1
- to                 count=3   syllables=1
- about              count=2   syllables=2
- an                 count=2   syllables=1
- bark               count=2   syllables=1
- beautiful          count=2   syllables=3
- dark               count=2   syllables=1
- flowers            count=2   syllables=2
- for                count=2   syllables=1
- night              count=2   syllables=1
- no                 count=2   syllables=1
- on                 count=2   syllables=1
- poem               count=2   syllables=1
- rest               count=2   syllables=1
- roots              count=2   syllables=1
- soft               count=2   syllables=1
- star               count=2   syllables=1
- what               count=2   syllables=1
- your               count=2   syllables=1
- among              count=1   syllables=2
- are                count=1   syllables=1
- beauty             count=1   syllables=2
- beyond             count=1   syllables=1
- birds              count=1   syllables=1
- bloom              count=1   syllables=1
- body               count=1   syllables=2
- broad              count=1   syllables=1
- but                count=1   syllables=1
- corsage            count=1   syllables=2
- crowd              count=1   syllables=1
- crowns             count=1   syllables=1
- cut                count=1   syllables=1
- daint              count=1   syllables=1
- dim-lit            count=1   syllables=2
- dogwood            count=1   syllables=2
- emerald            count=1   syllables=3
- eye                count=1   syllables=1
- fast               count=1   syllables=1
- five               count=1   syllables=1
- forest             count=1   syllables=2
- gem                count=1   syllables=1
- gloom              count=1   syllables=1
- grounded           count=1   syllables=2
- growing            count=1   syllables=2
- image              count=1   syllables=2
- inner              count=1   syllables=2
- is                 count=1   syllables=1
- it's               count=1   syllables=1
- keeps              count=1   syllables=1
- looking            count=1   syllables=2
- loves              count=1   syllables=1
- maples             count=1   syllables=1
- men                count=1   syllables=1
- moot               count=1   syllables=1
- moss               count=1   syllables=1
- not                count=1   syllables=1
- oak                count=1   syllables=1
- one                count=1   syllables=1
- originally         count=1   syllables=5
- over               count=1   syllables=2
- passing            count=1   syllables=2
- past               count=1   syllables=1
- pedestal           count=1   syllables=3
- perching           count=1   syllables=2
- petals             count=1   syllables=2
- pin                count=1   syllables=1
- prompt             count=1   syllables=1
- rain               count=1   syllables=1
- resolve            count=1   syllables=2
- shaded             count=1   syllables=2
- shoots             count=1   syllables=1
- shoulders          count=1   syllables=2
- siblings           count=1   syllables=2
- simply             count=1   syllables=2
- sin                count=1   syllables=1
- sky                count=1   syllables=1
- sleeps             count=1   syllables=1
- snow               count=1   syllables=1
- sun-ray            count=1   syllables=2
- surface            count=1   syllables=2
- takes              count=1   syllables=1
- their              count=1   syllables=1
- them               count=1   syllables=1
- themselves         count=1   syllables=2
- thing              count=1   syllables=1
- this               count=1   syllables=1
- thistle            count=1   syllables=2
- thorns             count=1   syllables=1
- tree               count=1   syllables=1
- under              count=1   syllables=2
- warding            count=1   syllables=2
- where              count=1   syllables=1
- white              count=1   syllables=1
- wrinkled           count=1   syllables=2
- written            count=1   syllables=2
- you're             count=1   syllables=1

~/dev/tokenroll [main *]
± % tokenroll examples/poetry_com_comments.roller

ROLL: poetry-com-comments
IDEAS: 7
TOKENS: 163
SYLLABLES: 298

IDEAS
- Publish t.t.warhawk Tao--"He goes where the wind has worn the lost one thin", revealing a pathway which is fully travelled by the spirit and this pathway can only be reached under this condition Freedom of all oppression and yokes like the Shekinah Glory.
- I thank you for the read for it touched me spiritual and I recalled this Glory I be meditating profound and deep. more » Like Reply 4 hours ago Greatestexplorer A hauntingly beautiful piece.
- I am particularly drawn to the image of the lonely shepherd standing between earth and heaven, where silence seems to hold memories that time cannot erase.
- The imagery of the stone rolling back and the garden awakening evokes a subtle resurrection motif, leaving the reader suspended between loss, hope and mystery.
- Beautifully atmospheric, William.
- Your closing lines linger long after the reading. more » Like Reply 5 hours ago EJ_Poems_Tux_26 The layering of imagery here is extraordinary.
- What starts as a quiet, pastoral scene of a solitary shepherd searching at dusk gradually reveals itself as a profound allegory of sacrifice and resurrection—especially with lines like "A tree on the hill—time will not say its name" and "Stone rolls back." Reading the English alongside the Classical Chinese 七律 (seven-character regulated verse) makes the emotional weight hit twice as hard; "指缝生钉" and "三朝石转" carry such haunting restraint. more » Like Reply 18 hours ago dkdk Fine imaginary used to leave a deep impression on the heart of reader Like Reply 3 days ago S.SINHA The lost one walks......Good one Like Reply 4 days ago × Close

TOKENS
- the                count=19  syllables=1
- and                count=10  syllables=1
- like               count=7   syllables=1
- of                 count=7   syllables=1
- ago                count=5   syllables=2
- reply              count=5   syllables=2
- as                 count=3   syllables=1
- hours              count=3   syllables=1
- more               count=3   syllables=1
- one                count=3   syllables=1
- this               count=3   syllables=1
- to                 count=3   syllables=1
- back               count=2   syllables=1
- be                 count=2   syllables=1
- between            count=2   syllables=2
- days               count=2   syllables=1
- deep               count=2   syllables=1
- for                count=2   syllables=1
- glory              count=2   syllables=2
- imagery            count=2   syllables=4
- is                 count=2   syllables=1
- lines              count=2   syllables=1
- lost               count=2   syllables=1
- on                 count=2   syllables=1
- pathway            count=2   syllables=2
- profound           count=2   syllables=2
- reader             count=2   syllables=2
- reading            count=2   syllables=2
- resurrection       count=2   syllables=4
- shepherd           count=2   syllables=2
- stone              count=2   syllables=1
- time               count=2   syllables=1
- where              count=2   syllables=1
- after              count=1   syllables=2
- all                count=1   syllables=1
- allegory           count=1   syllables=4
- alongside          count=1   syllables=3
- am                 count=1   syllables=1
- at                 count=1   syllables=1
- atmospheric        count=1   syllables=4
- awakening          count=1   syllables=4
- beautiful          count=1   syllables=3
- beautifully        count=1   syllables=4
- by                 count=1   syllables=1
- can                count=1   syllables=1
- cannot             count=1   syllables=2
- carry              count=1   syllables=2
- chinese            count=1   syllables=2
- classical          count=1   syllables=3
- close              count=1   syllables=1
- closing            count=1   syllables=2
- condition          count=1   syllables=3
- dkdk               count=1   syllables=1
- drawn              count=1   syllables=1
- dusk               count=1   syllables=1
- earth              count=1   syllables=1
- ej                 count=1   syllables=1
- emotional          count=1   syllables=4
- english            count=1   syllables=2
- erase              count=1   syllables=2
- especially         count=1   syllables=4
- evokes             count=1   syllables=2
- extraordinary      count=1   syllables=5
- fine               count=1   syllables=1
- freedom            count=1   syllables=2
- fully              count=1   syllables=2
- garden             count=1   syllables=2
- goes               count=1   syllables=1
- good               count=1   syllables=1
- gradually          count=1   syllables=3
- greatestexplorer   count=1   syllables=5
- hard               count=1   syllables=1
- has                count=1   syllables=1
- haunting           count=1   syllables=2
- hauntingly         count=1   syllables=3
- he                 count=1   syllables=1
- heart              count=1   syllables=1
- heaven             count=1   syllables=2
- here               count=1   syllables=1
- hill               count=1   syllables=1
- hit                count=1   syllables=1
- hold               count=1   syllables=1
- hope               count=1   syllables=1
- image              count=1   syllables=2
- imaginary          count=1   syllables=5
- impression         count=1   syllables=3
- it                 count=1   syllables=1
- its                count=1   syllables=1
- itself             count=1   syllables=2
- layering           count=1   syllables=2
- leave              count=1   syllables=1
- leaving            count=1   syllables=2
- linger             count=1   syllables=2
- lonely             count=1   syllables=3
- long               count=1   syllables=1
- loss               count=1   syllables=1
- makes              count=1   syllables=1
- me                 count=1   syllables=1
- meditating         count=1   syllables=4
- memories           count=1   syllables=2
- motif              count=1   syllables=2
- mystery            count=1   syllables=3
- name               count=1   syllables=1
- not                count=1   syllables=1
- only               count=1   syllables=2
- oppression         count=1   syllables=3
- particularly       count=1   syllables=5
- pastoral           count=1   syllables=3
- piece              count=1   syllables=1
- poems              count=1   syllables=1
- publish            count=1   syllables=2
- quiet              count=1   syllables=1
- reached            count=1   syllables=2
- read               count=1   syllables=1
- recalled           count=1   syllables=3
- regulated          count=1   syllables=4
- restraint          count=1   syllables=2
- revealing          count=1   syllables=3
- reveals            count=1   syllables=2
- rolling            count=1   syllables=2
- rolls              count=1   syllables=1
- sacrifice          count=1   syllables=3
- say                count=1   syllables=1
- scene              count=1   syllables=1
- searching          count=1   syllables=2
- seems              count=1   syllables=1
- seven-character    count=1   syllables=5
- shekinah           count=1   syllables=3
- silence            count=1   syllables=2
- sinha              count=1   syllables=2
- solitary           count=1   syllables=4
- spirit             count=1   syllables=2
- spiritual          count=1   syllables=3
- standing           count=1   syllables=2
- starts             count=1   syllables=1
- subtle             count=1   syllables=2
- such               count=1   syllables=1
- suspended          count=1   syllables=3
- tao                count=1   syllables=1
- thank              count=1   syllables=1
- that               count=1   syllables=1
- thin               count=1   syllables=1
- touched            count=1   syllables=2
- travelled          count=1   syllables=3
- tree               count=1   syllables=1
- tux                count=1   syllables=1
- twice              count=1   syllables=1
- under              count=1   syllables=2
- used               count=1   syllables=2
- verse              count=1   syllables=1
- walks              count=1   syllables=1
- warhawk            count=1   syllables=2
- weight             count=1   syllables=1
- what               count=1   syllables=1
- which              count=1   syllables=1
- will               count=1   syllables=1
- william            count=1   syllables=2
- wind               count=1   syllables=1
- with               count=1   syllables=1
- worn               count=1   syllables=1
- yokes              count=1   syllables=1
- you                count=1   syllables=1
- your               count=1   syllables=1

