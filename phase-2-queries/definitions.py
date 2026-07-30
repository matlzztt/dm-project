"""
Phase 2 - definitions pass.

The failure this exists for: `Rouse Check` appears in 416 of the 3,751
documents, `Willpower` in 456. Term frequency cannot separate the one page
that *defines* a term from the hundreds that *use* it, and the embedding pass
turns out to fail identically -- it ranks Discipline powers whose **Cost** is
"One Rouse Check" above the page defining the mechanic. That is not a tuning
miss in either case. Both are similarity measures, and a page that uses a term
genuinely *is* similar to a question about it. Neither has any notion of "this
one is the definition".

So the notion has to be supplied. Two signals do most of the work, and both
are properties of how rulebooks are written rather than of this corpus:

**Heading centrality.** A definition sits under a heading that *is* the term,
not one that merely contains it. Scoring the overlap against the union of both
token sets -- rather than just counting shared tokens -- is what separates
`Touchstones` from `Stains from Touchstone Actions`, which is exactly the pair
that made the first version of this useless.

**Definitional phrasing.** Rulebooks introduce a term in a small number of
grammatical frames: "Willpower measures...", "Desire reflects...", "To make a
Rouse Check, the player rolls a single die." The last one matters because
`Rouse Check` has no heading anywhere in the corpus -- it is defined under
*Rousing the Blood* -- so heading centrality alone can never find it.

Scored as its own ranked pass and fused with the others, rather than folded in
as a boost, so that it can be evaluated and disabled independently.
"""

from __future__ import annotations

import re

# Words that carry the *question* rather than the term being asked about.
# `tokenize` already drops 'what', 'is', 'a', 'the', 'does'; these are what
# survive it and would otherwise dilute the term. 'what does humanity mean'
# must reduce to {humanity}, or the heading match is measured against a token
# no heading will ever contain.
ASK_WORDS = {
    "mean", "meaning", "means", "definition", "define", "defined", "explain",
    "explanation", "describe", "tell", "me", "about", "work", "works", "exactly",
    "term", "called", "call", "stand", "stands",
}

# The frames a rulebook uses to introduce a term. Kept deliberately small:
# every one of these was read off an actual definition in the corpus, and a
# looser pattern ('X can', 'X has') matches usages just as often as definitions,
# which would put the pass back where it started.
_FRAMES = (
    r"(?:is|are|was|were)\b",
    r"(?:represents?|reflects?|measures?|means?|indicates?|describes?)\b",
    r"refers?\s+to\b",
    r"(?:gives?|gauges?|tracks?)\b",
)
_LEAD = r"(?:to\s+(?:make|use|take|perform)\s+(?:a|an|the)\s+)"


# A term is short. 'Rouse Check', 'Blood Potency', 'chronicle Tenet' -- V5's
# vocabulary is one to three words, and asking for a definition means naming
# one. Past that the question is a description of a situation, not a term:
# 'my character is hurt and needs to patch themselves up' has seven content
# words and no definition to find.
#
# This bound is what keeps the pass from firing on everything. Without it the
# pass ran on all 30 held-out questions and cut paraphrase hit@3 from 33% to
# 11%, because it injected forty weakly-matching documents into the fusion for
# questions that were never asking what a word meant.
#
# 3, not 4, for a reason worth keeping: at 4 the pass fires on 'bestial failure
# hunger dice', which names two things rather than asking about one, and pushes
# the section actually titled *Bestial Failure* to second place behind *Hunger
# Dice*. Both halves of such a query are real headings, so the pass has no way
# to tell which one is being asked about.
MAX_TERM_TOKENS = 3

# Below this, a heading and a term are not the same thing. A long query
# necessarily scores low against every short heading, so this also acts as a
# second, softer guard against the pass firing on prose questions.
MIN_CENTRALITY = 0.3


def term_tokens(query_tokens: list[str]) -> list[str]:
    """The tokens naming the thing asked about, with the asking removed.

    Empty when the query is too long to be naming a term, which switches the
    definitions pass off for that query entirely.
    """
    term = [t for t in query_tokens if t not in ASK_WORDS]
    return term if len(term) <= MAX_TERM_TOKENS else []


_ASK_PREFIX = re.compile(
    r"^\s*(?:what(?:'s| is| are| does| do)?|define|explain)\s+(?:a|an|the)?\s*",
    re.I)
_ASK_SUFFIX = re.compile(r"\s+(?:mean|means|meaning|do|does|work|works)\s*\??\s*$", re.I)


def normalize(s: str) -> str:
    """Lowercase, letters and digits only, single-spaced."""
    return " ".join(re.findall(r"[a-z0-9]+", (s or "").lower()))


def bare_term(query: str) -> str:
    """The query with the question stripped off: 'what is a haven' -> 'haven'."""
    q = _ASK_SUFFIX.sub("", _ASK_PREFIX.sub("", query or ""))
    return normalize(q)


def exact_title(name: str, term: str) -> bool:
    """Is this heading precisely the term, stop words and all?

    The token-set tests deliberately drop stop words, which makes *Blood of
    Potency* -- a Blood Sorcery ritual -- indistinguishable from *Blood
    Potency*, the mechanic. Both reduce to {blood, potency}, so they tied at
    perfect centrality and the ritual won on id order. Comparing the full
    normalised strings is the one test that separates them, and an exact title
    match is in any case the strongest evidence a section defines a term.
    """
    if not term:
        return False
    n = normalize(name)
    return n == term or n == term + "s" or n + "s" == term


def phrase_score(text: str, term: str) -> float:
    """Does this document introduce `term`, or merely use it?

    Two frames, weighted apart. A leading 'To make a Rouse Check...' is a much
    stronger signal than 'X is', which also matches plenty of ordinary prose.
    Only the first stretch of the document is examined: a rulebook defines a
    term where it introduces it, and a definitional sentence buried on the
    third page of a long section is almost always defining something else.
    """
    if not term:
        return 0.0
    head = text[:1500].lower()
    t = re.escape(term.lower())
    if re.search(_LEAD + t + r"\b", head):
        return 1.0
    for frame in _FRAMES:
        if re.search(r"\b(?:a|an|the)?\s*" + t + r"s?\b[^.]{0,24}?\s" + frame, head):
            return 0.6
    return 0.0


def centrality(head_tokens: set[str], term: set[str]) -> float:
    """How completely the heading and the term are the same thing.

    Jaccard, not overlap count. `Touchstones` -> {touch} against a term
    {touch} scores 1.0; `Stains from Touchstone Actions` ->
    {stai, from, touch, acti} scores 0.25 on the same term. Counting shared
    tokens would rank them equally, which is precisely the mistake -- extra
    words in a heading mean the section is *about* something else that merely
    involves the term.
    """
    if not head_tokens or not term:
        return 0.0
    return len(head_tokens & term) / len(head_tokens | term)
