"""Core pipeline: source text to ideas, tokens, and syllable metadata."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import Iterable

from tokenroll.linguistics import estimate_syllables, split_ideas, tokenize
from tokenroll.models import Idea, Token, TokenRoll


class TokenRoller:
    """Turn text into a reusable TokenRoll object."""

    def roll_text(
        self,
        text: str,
        *,
        name: str = "untitled",
        source: str = "inline",
        url: str | None = None,
        token_scope: int | None = None,
        syllable_scope: int | None = None,
        min_token_length: int = 2,
        stop_words: Iterable[str] = (),
    ) -> TokenRoll:
        if token_scope is not None and token_scope < 1:
            raise ValueError("token_scope must be greater than zero")
        if syllable_scope is not None and syllable_scope < 1:
            raise ValueError("syllable_scope must be greater than zero")

        stop = {word.lower() for word in stop_words}
        idea_texts = split_ideas(text)
        counts: Counter[str] = Counter()
        token_ideas: dict[str, list[str]] = defaultdict(list)
        ideas: list[Idea] = []

        for index, idea_text in enumerate(idea_texts, start=1):
            words = [word for word in tokenize(idea_text, min_token_length) if word not in stop]
            idea_id = f"idea-{index:04d}"
            ideas.append(Idea(
                id=idea_id,
                text=idea_text,
                tokens=words,
                source=source,
            ))
            counts.update(words)
            for word in dict.fromkeys(words):
                token_ideas[word].append(idea_id)

        ranked = sorted(counts, key=lambda word: (-counts[word], word))
        if token_scope is not None:
            ranked = ranked[:token_scope]

        selected: list[Token] = []
        used_syllables = 0
        for word in ranked:
            syllables = estimate_syllables(word)
            if syllable_scope is not None and used_syllables + syllables > syllable_scope:
                continue
            selected.append(Token(
                text=word,
                count=counts[word],
                syllables=syllables,
                ideas=token_ideas[word],
            ))
            used_syllables += syllables

        return TokenRoll(
            name=name,
            ideas=ideas,
            tokens=selected,
            sources=[source],
            url=url,
            syllable_count=used_syllables,
            metadata={
                "token_scope": token_scope,
                "syllable_scope": syllable_scope,
                "min_token_length": min_token_length,
                "unique_token_count": len(counts),
                "returned_token_count": len(selected),
                "idea_count": len(ideas),
                "syllable_method": "heuristic_english",
            },
        )
