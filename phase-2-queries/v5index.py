"""
Phase 2 - retrieval index over the Phase 1 corpus.

Builds one searchable index from every extraction output: Discipline records,
stat blocks, verified tables and prose chunks. Scoring is BM25 over the text
with a separate, boosted pass over each document's name and breadcrumb, because
a rules lookup is usually a lookup *by name* ('Blood Potency', 'Dread Gaze')
and a plain body-text match buries those under passing mentions.

Lexical, not semantic, and deliberately so for now:
  * it runs with no model download and no network, which matters for a tool
    used at the table;
  * V5 questions are full of exact terms -- 'Rouse Check', 'Blood Potency',
    clan and Discipline names -- that lexical search handles well; and
  * it leaves a clean seam: add an embedding score later and combine, rather
    than rebuild.

Its weakness is the mirror image: paraphrase without shared vocabulary
('how do I calm someone down' vs 'Quell the Beast') will miss. `evaluate.py`
measures exactly that rather than assuming.

Build:  python3 v5index.py
"""

from __future__ import annotations

import json
import math
import os
import pickle
import re
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(os.path.dirname(HERE), "phase-1-extraction", "out")
INDEX_PATH = os.path.join(HERE, "index.pkl")

K1 = 1.5
B = 0.75
NAME_BOOST = 3.0      # a hit in the name/breadcrumb counts this much more
FIELD_BOOST = 1.6     # ...and in a stat block's own fields
PHRASE_BOOST = 3.5    # ...and an adjacent word pair, which is usually the term
PREFIX_BOOST = 2.0    # ...and a stem-level match against a heading
PREFIX_LEN = 4        # 'rouse' and 'rousing' share 'rous'

# Weight of the embedding pass in the rank fusion. See `_blend`.
SEMANTIC_WEIGHT = 0.5
SEMANTIC_POOL = 150   # documents the embedding pass may add on its own merit
RRF_K = 60            # the standard constant from the rank-fusion literature

# Weight of the definitions pass. See definitions.py for why neither of the
# other two passes can answer 'what is a Rouse Check'.
DEFINITION_WEIGHT = 0.7
DEFINITION_POOL = 40

# A tie-break, not a filter. When several books have an equally-titled section,
# a *definitional* question wants the core rulebook: a game line defines its
# vocabulary once in the core book and its supplements assume it. Without this,
# 'what is diablerie' returns Gehenna War's discussion of diablerie in wartime
# ahead of the rules that define it, and 'what is a herd' returns a Player's
# Guide merits page ahead of the Background.
#
# Deliberately small, and added only inside the definitions pass. It decides
# ties; it does not let a weak core match beat a strong supplement one, which
# matters because plenty of terms -- the Lasombra, the Beckoning, the Rack --
# are defined *only* in supplements and must still win outright there.
CORE_BOOK_BONUS = 0.5
CORE_BOOKS = ("vampire the masquerade 5th edition",
              "vampire: the masquerade 5th edition (core)")

def bigrams(tokens: list[str]) -> list[str]:
    """Adjacent token pairs.

    V5's vocabulary is largely two-word terms -- Rouse Check, Blood Potency,
    Blood Bond, Predator Type -- whose individual words are common across the
    whole corpus and so carry almost no IDF. 'What does a Rouse Check do'
    returned an unrelated sidebar called 'The OK Check In' until pairs were
    indexed: 'rouse' alone appears in nearly every Discipline power, but
    'rouse check' as a pair is precise.
    """
    return [f"{a}_{b}" for a, b in zip(tokens, tokens[1:])]

# Words that carry no discriminating power in a corpus that is entirely about
# vampires. 'blood' is deliberately *not* here: it is load-bearing in V5.
STOP = {
    "the", "a", "an", "of", "and", "or", "to", "in", "on", "at", "for", "with",
    "is", "are", "be", "as", "by", "it", "its", "this", "that", "from", "can",
    "do", "does", "how", "what", "when", "which", "who", "you", "your", "i",
    "if", "not", "but", "they", "their", "them", "there", "then", "than",
}


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9']+", (text or "").lower())
    out = []
    for w in words:
        if w in STOP or len(w) < 2:
            continue
        # Light stemming, plurals only. An earlier version also stripped a
        # trailing 'es', which mangled 'rouse' -> 'rou' while 'rouses' became
        # 'rouse' -- so the single most common mechanic in V5, the Rouse Check,
        # could not be found by name. Stripping only a final 's' keeps
        # 'ritual/rituals' and 'attack/attacks' joined without inventing stems.
        if len(w) > 4 and w.endswith("ies"):
            w = w[:-3] + "y"
        elif len(w) > 3 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
            w = w[:-1]
        out.append(w)
    return out


# ------------------------------------------------------------------ loading

def load_docs(corpus: str) -> list[dict]:
    docs: list[dict] = []

    def add(**kw):
        kw.setdefault("fields", {})
        docs.append(kw)

    powers = os.path.join(corpus, "powers.json")
    if os.path.exists(powers):
        for r in json.load(open(powers, encoding="utf-8")):
            body = " ".join(str(r.get(f) or "") for f in
                            ("description", "system", "cost", "duration", "dice_pools",
                             "amalgam", "ingredients", "process"))
            add(id=r["id"], book=r["book"], kind=r["kind"], name=r["name"],
                breadcrumb=f"{r['chapter']} > {r['discipline']} > Level {r['level']}",
                page=r["printed_page"], text=body,
                fields={k: r[k] for k in ("discipline", "level", "cost", "system",
                                          "duration", "dice_pools", "amalgam")
                        if r.get(k)})

    disc = os.path.join(corpus, "disciplines.json")
    if os.path.exists(disc):
        for r in json.load(open(disc, encoding="utf-8")):
            add(id=f"discipline.{r['name'].lower()}", book=r["book"], kind="discipline",
                name=r["name"], breadcrumb=r["chapter"], page=r["printed_page"],
                text=" ".join(str(r.get(k) or "") for k in
                              ("characteristics", "lore", "nicknames", "type",
                               "masquerade_threat", "blood_resonance")),
                fields={k: r[k] for k in ("type", "blood_resonance", "nicknames")
                        if r.get(k)})

    clans = os.path.join(corpus, "clans.json")
    if os.path.exists(clans):
        for r in json.load(open(clans, encoding="utf-8")):
            disc = ", ".join(d["name"] for d in r["disciplines"])
            add(id=r["id"], book=r["book"], kind="clan", name=r["clan"],
                breadcrumb=r["chapter"], page=r["printed_page"],
                text=" ".join([disc, r.get("bane") or ""] +
                              [d["note"] for d in r["disciplines"]]),
                fields={"disciplines": disc, "bane": r.get("bane") or ""})

    # Quarantined blocks are excluded. Phase 1 flags a block when its name or
    # fields look wrong -- no name found, a name shared by several blocks, an
    # Attributes line missing Attributes -- and the whole point of that gate is
    # that the result is not trustworthy enough to state as fact. Indexing them
    # anyway would serve exactly the plausible-but-wrong answers the gate
    # exists to catch.
    #
    # This had no effect until the setting books were added: the first four
    # books flagged nothing, so the omission was invisible. It is live now, at
    # 12 blocks of 691 -- down from 51 of 679, because the gate turned out to
    # be dropping good records. See the Phase 1 README.
    for f in sorted(_glob(corpus, ".statblocks.json")):
        for r in json.load(open(f, encoding="utf-8")):
            if r.get("needs_review"):
                continue
            add(id=r["id"], book=r["book"], kind=r["kind"], name=r["name"],
                breadcrumb=" > ".join(x for x in (r.get("chapter"), r.get("section")) if x),
                page=r["printed_page"],
                text=" ".join(f"{k} {v}" for k, v in r["fields"].items()),
                fields=r["fields"])

    # Predator types. Hand-transcribed rather than extracted, because those
    # pages are prose: a paragraph and a bullet list per type, with nothing for
    # a style-driven extractor to key on. They are indexed as their own kind
    # because 'how does this character feed' is a question with a closed set of
    # answers, and a ranked prose passage is the wrong shape for it.
    preds = os.path.join(corpus, "predator_types.json")
    if os.path.exists(preds):
        for r in json.load(open(preds, encoding="utf-8")):
            body = " ".join(str(r.get(k) or "") for k in
                            ("advantages", "flaws", "restrictions", "pool", "note"))
            src = r.get("source") or ""
            book = src.split(",")[0].strip() or "Player's Guide"
            page = int(re.search(r"p\.(\d+)", src).group(1)) if "p." in src else 0
            add(id=f"predator.{slugify(r['name'])}", book=book, kind="predator_type",
                name=r["name"], breadcrumb="Predator Types", page=page,
                text=" ".join([" or ".join(r.get("specialty", [])),
                               " or ".join(r.get("discipline", [])), body]),
                fields={k: v for k, v in r.items() if k not in ("name", "kind")})

    chargen = os.path.join(corpus, "character_creation.json")
    if os.path.exists(chargen):
        c = json.load(open(chargen, encoding="utf-8"))
        add(id="reference.character-creation", book="Player's Guide",
            kind="reference", name="Character Creation Limits",
            breadcrumb="Vampire Traits and Types Summary Sheet", page=62,
            text=("attribute spread skill distribution discipline dots "
                  "advantage flaw points humanity generation blood potency "
                  "childer neonate ancilla thin-blood " + json.dumps(c)),
            fields=c)

    tables = os.path.join(corpus, "tables_verified.json")
    if os.path.exists(tables):
        for t in json.load(open(tables, encoding="utf-8")):
            if t["status"] != "table":
                continue
            add(id=f"table.{t['id']}", book=t["book"], kind="table", name=t["title"],
                breadcrumb="Tables", page=t["printed_page"],
                text=" ".join(" ".join(row) for row in t["rows"]),
                fields={"markdown": t["markdown"], "confidence": t["confidence"]})

    for f in sorted(_glob(corpus, ".chunks.jsonl")):
        for line in open(f, encoding="utf-8"):
            c = json.loads(line)
            add(id=c["id"], book=c["book"], kind=c["kind"],
                name=c.get("subsection") or c.get("section") or c.get("chapter") or "",
                breadcrumb=" > ".join(x for x in (c.get("chapter"), c.get("section"),
                                                  c.get("subsection")) if x),
                page=c["printed_page"], page_end=c.get("printed_page_end"),
                text=c["text"])

    attach_xrefs(docs, corpus)
    return docs


def attach_xrefs(docs: list[dict], corpus: str) -> int:
    """Hang each record's resolved '(see p. N)' links on the document.

    `resolve_xrefs.py` has been resolving these since 2026-07-30 and nothing
    consumed them, so a result that the book itself cross-references to another
    page arrived with that link thrown away.

    Two things this deliberately does not do. It does not add documents, so the
    corpus is unchanged. And it does not touch `text`, so the fingerprint --
    which hashes id and text *length* -- does not move and the vectors stay
    valid. That is the whole reason this is a metadata pass: the alternative,
    appending 'see also' text to the indexed body, would have changed what
    every affected document means to the ranker and cost a re-encode to find
    out whether it helped.

    Only targets that are themselves in the index are kept. A link to a
    document that is not indexed -- a flagged stat block, a page in Boston by
    Night -- is a link that would render as a dead reference.
    """
    known = {d["id"]: d for d in docs}
    attached = 0
    for path in _glob(corpus, ".linked.json"):
        for rec in json.load(open(path, encoding="utf-8")):
            doc = known.get(rec.get("id"))
            if doc is None or not rec.get("xrefs"):
                continue
            # Grouped by the page the book actually cites, not by chunk. A
            # printed '(see p. 219)' points at a page, and the resolver
            # faithfully returns every record on it -- four prose chunks in
            # that one case. Listing them as four separate 'see also' links
            # would imply the book made four references. One link per cited
            # page, naming the sections on it, is what the citation says.
            pages: dict[tuple, dict] = {}
            for x in rec["xrefs"]:
                for t in x.get("targets", []):
                    if t["id"] not in known or t["id"] == doc["id"]:
                        continue
                    tgt = known[t["id"]]
                    key = (tgt.get("book", ""), t.get("printed_page"))
                    link = pages.setdefault(key, {
                        "book": key[0], "page": key[1],
                        "printed_as": x.get("raw", "").strip("( "),
                        "sections": [], "ids": []})
                    name = (t.get("name") or "").strip()
                    if name and name not in link["sections"]:
                        link["sections"].append(name)
                    link["ids"].append(t["id"])
            if pages:
                doc["see_also"] = sorted(pages.values(),
                                         key=lambda l: (l["book"], l["page"] or 0))
                attached += 1
    return attached


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")


def _glob(d: str, suffix: str) -> list[str]:
    return [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.endswith(suffix)]


# ------------------------------------------------------------------ indexing

class Index:
    semantic = None   # set by `load`/`attach_semantic` when vectors are built

    def __init__(self, docs: list[dict]):
        self.docs = docs
        self.text_post: dict[str, list[tuple[int, int]]] = defaultdict(list)
        self.name_post: dict[str, list[tuple[int, int]]] = defaultdict(list)
        self.field_post: dict[str, list[tuple[int, int]]] = defaultdict(list)
        self.phrase_post: dict[str, list[tuple[int, int]]] = defaultdict(list)
        # Heading tokens truncated to a common stem. A definition lives under a
        # heading ('Rousing the Blood') whose wording rarely matches how the
        # question is phrased ('Rouse Check'), and term frequency cannot tell a
        # definition from its three hundred usages.
        self.prefix_post: dict[str, list[tuple[int, int]]] = defaultdict(list)
        self.dl: list[int] = []
        self.nl: list[int] = []

        # The heading alone, stemmed the same way query terms are. Kept apart
        # from `name_post` (which folds in the breadcrumb) because the
        # definitions pass measures how completely a heading *is* the term, and
        # an inherited breadcrumb would dilute every heading with its chapter.
        self.head_tokens: list[set[str]] = []

        for i, d in enumerate(docs):
            self.head_tokens.append({t[:PREFIX_LEN] for t in tokenize(d["name"] or "")})
            toks = tokenize(d["text"])
            name_toks = tokenize(f"{d['name']} {d.get('breadcrumb','')}")
            for w, c in Counter(bigrams(toks) + bigrams(name_toks)).items():
                self.phrase_post[w].append((i, c))
            for w, c in Counter(x[:PREFIX_LEN] for x in name_toks
                                if len(x) >= PREFIX_LEN).items():
                self.prefix_post[w].append((i, c))
            t = Counter(toks)
            n = Counter(name_toks)
            fl = Counter(tokenize(" ".join(str(v) for v in (d.get("fields") or {}).values())))
            for w, c in t.items():
                self.text_post[w].append((i, c))
            for w, c in n.items():
                self.name_post[w].append((i, c))
            for w, c in fl.items():
                self.field_post[w].append((i, c))
            self.dl.append(sum(t.values()))
            self.nl.append(sum(n.values()))

        self.N = len(docs)
        self.avgdl = (sum(self.dl) / self.N) if self.N else 1
        self.avgnl = (sum(self.nl) / self.N) if self.N else 1

    def _bm25(self, post, w, lengths, avg, scores, weight):
        pl = post.get(w)
        if not pl:
            return
        idf = math.log(1 + (self.N - len(pl) + 0.5) / (len(pl) + 0.5))
        for i, tf in pl:
            denom = tf + K1 * (1 - B + B * (lengths[i] / (avg or 1)))
            scores[i] += weight * idf * (tf * (K1 + 1)) / (denom or 1)

    def _definition_ranks(self, qs: list[str], lex: dict[int, float],
                          query: str = "") -> dict[int, int]:
        """Rank documents by how much they look like *the definition* of the term.

        Restricted to documents the lexical pass already found, plus any whose
        heading overlaps the term. Scanning all 3,751 documents with the phrase
        regex would cost more than the whole query and could only add documents
        that mention the term nowhere.
        """
        import definitions

        term = definitions.term_tokens(qs)
        if not term:
            return {}
        stems = {t[:PREFIX_LEN] for t in term}
        phrase = " ".join(term)
        bare = definitions.bare_term(query)

        candidates = set(lex)
        for i, ht in enumerate(self.head_tokens):
            if ht & stems:
                candidates.add(i)

        scored: list[tuple[float, int]] = []
        for i in candidates:
            # A section that defines a multi-word term must at least *mention*
            # every word of it. Without this, 'who is the prince of chicago'
            # promoted a section headed 'The Prince' that contains the word
            # Chicago nowhere at all -- it is Milwaukee's prince, in a book
            # whose title happens to say Chicago. Heading centrality scored it
            # 0.5 on 'prince' alone and never noticed the other half of the
            # query was absent.
            if len(stems) > 1:
                hay = ((self.docs[i].get("name") or "") + " " +
                       (self.docs[i].get("text") or "")).lower()
                if not all(s in hay for s in stems):
                    continue
            c = definitions.centrality(self.head_tokens[i], stems)
            p = definitions.phrase_score(self.docs[i].get("text") or "", phrase)
            # A weak heading overlap is not evidence of anything; only the
            # strong 'To make a Rouse Check...' frame earns a place on its own,
            # and it has to, since no heading in the corpus is 'Rouse Check'.
            if c < definitions.MIN_CENTRALITY and p < 1.0:
                continue
            # Centrality dominates: a section titled with the term is the
            # likeliest definition, and the phrase check mainly rescues terms
            # that have no heading of their own at all. An exact title match
            # outranks both -- it is the least ambiguous evidence available.
            e = 1.5 if definitions.exact_title(self.docs[i].get("name") or "", bare) else 0.0
            core = CORE_BOOK_BONUS if (self.docs[i]["book"] or "").lower() in CORE_BOOKS else 0.0
            scored.append((2.0 * c + p + e + core, i))
        scored.sort(key=lambda x: (-x[0], self.docs[x[1]]["id"]))
        return {i: r for r, (_s, i) in enumerate(scored[:DEFINITION_POOL], 1)}

    def _blend(self, lex: dict[int, float], query: str, weight: float,
               def_rank: dict[int, int], def_weight: float
               ) -> tuple[dict[int, float], dict[int, tuple[int, int, int]]]:
        """Fuse the ranked passes by *rank*, not by score.

        Combining the raw scores does not work, and the way it fails is worth
        recording. BM25 is unbounded and query-dependent; bge cosines are
        squeezed into roughly [0.30, 0.79], where even an unrelated document
        scores 0.5. Normalising each side against its own maximum -- the
        obvious fix -- still failed, because BM25's top scores are densely
        packed: dividing by the maximum leaves a crowd of loosely-related
        documents sitting at 0.7-1.0, which outvotes a genuine semantic hit at
        0.88. On 'does the blood taste different depending on the person's
        mood' the embedding pass ranked *Resonance* (p.226) second and the
        blend still discarded it for a power called *A Taste for Blood*, which
        scored 1.0 on the word 'taste' alone.

        Reciprocal rank fusion sidesteps the calibration problem entirely: only
        each pass's ordering is used, so neither score's scale or spread can
        dominate. Held-out paraphrase hit@3 went 11% -> 33% on the same
        embeddings purely by changing how the two were combined.

        RRF_K controls how sharply rank 1 is favoured over rank 10; 60 is the
        standard value and is deliberately not tuned here, since the evaluation
        set is far too small to justify fitting a second parameter to it.
        """
        lex_rank = {i: r for r, (i, _) in
                    enumerate(sorted(lex.items(), key=lambda kv: -kv[1]), 1)}
        sem_rank: dict[int, int] = {}
        if self.semantic is not None and weight:
            import numpy as np
            sem = self.semantic.scores(query)
            pool = min(SEMANTIC_POOL, len(sem))
            sem_rank = {int(i): r for r, i in enumerate(np.argsort(-sem)[:pool], 1)}

        passes = [(lex_rank, 1.0), (sem_rank, weight), (def_rank, def_weight)]
        combined: dict[int, float] = {}
        ranks: dict[int, tuple[int, int, int]] = {}
        # A document any single pass ranks highly joins the candidate set even
        # with no lexical match at all -- that is the entire point. 'Quell the
        # Beast' shares no word with 'calm down a frenzying vampire', so its
        # BM25 score is exactly zero and it can only arrive this way.
        for i in set().union(*(set(p) for p, _ in passes)):
            combined[i] = sum((w / (RRF_K + p[i])) if i in p else 0.0
                              for p, w in passes)
            ranks[i] = tuple(p.get(i, 0) for p, _ in passes)
        return combined, ranks

    def search_many(self, queries: list[str], k: int = 8, **kw) -> list[dict]:
        """Search several phrasings of one question and fuse the result lists.

        This is the query-side counterpart to `_blend`, and it exists because
        of what three measurements ruled out. Encoder capacity is not the
        constraint (bge-base retrieved nothing new), ranking is not (HELD OUT 4
        and 5 are flat across every pass), and representation is not
        (`granularity_probe.py`: the answer's own paragraph never outscores the
        document that won). What is left is the *question*: a topically
        plausible passage sits nearer the question than the answer does, by
        about 0.056 cosine, and nothing done to the corpus moves that.

        A second phrasing is a second draw from that space. It cannot help when
        the answer is far from every phrasing, and it costs nothing when the
        first phrasing already works, so the honest claim is narrow: it widens
        recall, and only where the rewrite lands nearer the rules vocabulary
        than the player's words did.

        Fused by rank with the same RRF constant as the passes, for the same
        reason: the fused scores of two different queries are on two different
        scales and are not comparable, but their orderings are.
        """
        seen: dict[str, dict] = {}
        ranks: dict[str, dict[int, int]] = {}
        pool = max(k, 50)
        for qi, q in enumerate(queries):
            if not q or not q.strip():
                continue
            for rank, hit in enumerate(self.search(q, k=pool, **kw), 1):
                seen.setdefault(hit["id"], hit)
                ranks.setdefault(hit["id"], {})[qi] = rank

        fused = []
        for doc_id, per_query in ranks.items():
            score = sum(1.0 / (RRF_K + r) for r in per_query.values())
            hit = dict(seen[doc_id])
            hit["score"] = round(score, 6)
            # Which phrasing found it, and where. A result found only by the
            # rewrite is the case this method exists for, and one found only by
            # the original is the case where the rewrite drifted off-topic.
            hit["matched_by"] = sorted(per_query)
            hit["rank_per_query"] = per_query
            fused.append(hit)
        fused.sort(key=lambda h: (-h["score"], h["id"]))
        return fused[:k]

    def search(self, query: str, k: int = 8, kind: str | None = None,
               book: str | None = None, exclude_flavour: bool = True,
               semantic_weight: float | None = None,
               definition_weight: float | None = None) -> list[dict]:
        qs = tokenize(query)
        if not qs:
            return []
        scores: dict[int, float] = defaultdict(float)
        for w in qs:
            self._bm25(self.text_post, w, self.dl, self.avgdl, scores, 1.0)
            self._bm25(self.name_post, w, self.nl, self.avgnl, scores, NAME_BOOST)
            self._bm25(self.field_post, w, self.dl, self.avgdl, scores, FIELD_BOOST)
        for w in {x[:PREFIX_LEN] for x in qs if len(x) >= PREFIX_LEN}:
            self._bm25(self.prefix_post, w, self.nl, self.avgnl, scores, PREFIX_BOOST)
        for w in bigrams(qs):
            self._bm25(self.phrase_post, w, self.dl, self.avgdl, scores, PHRASE_BOOST)

        weight = SEMANTIC_WEIGHT if semantic_weight is None else semantic_weight
        dweight = DEFINITION_WEIGHT if definition_weight is None else definition_weight
        if getattr(self, "semantic", None) is None:
            weight = 0.0

        parts: dict[int, tuple[int, int, int]] = {}
        if weight or dweight:
            drank = self._definition_ranks(qs, scores, query) if dweight else {}
            scores, parts = self._blend(scores, query, weight, drank, dweight)

        out = []
        for i, s in scores.items():
            d = self.docs[i]
            if kind and d["kind"] != kind:
                continue
            if book and book.lower() not in d["book"].lower():
                continue
            if exclude_flavour and d["kind"] == "flavour":
                continue
            out.append((s, i, d))
        out.sort(key=lambda x: (-x[0], x[2]["id"]))
        res = []
        for s, i, d in out[:k]:
            r = {"score": round(s, 5), **d}
            if i in parts:
                # Which pass found it, and where each ranked it (0 = not found
                # by that pass). Kept so a bad result can be attributed to a
                # pass rather than guessed at.
                r["lex_rank"], r["sem_rank"], r["def_rank"] = parts[i]
            res.append(r)
        return res


    # Persisted as plain data rather than a pickled instance: a pickled class
    # is bound to the module it was defined in, so an index built by running
    # this file as a script cannot be loaded by another script importing it.
    def to_dict(self) -> dict:
        return {"docs": self.docs, "text_post": dict(self.text_post),
                "name_post": dict(self.name_post), "field_post": dict(self.field_post),
                "phrase_post": dict(self.phrase_post),
                "prefix_post": dict(self.prefix_post), "dl": self.dl, "nl": self.nl}

    @classmethod
    def from_dict(cls, d: dict) -> "Index":
        self = cls.__new__(cls)
        self.docs = d["docs"]
        self.text_post = defaultdict(list, d["text_post"])
        self.name_post = defaultdict(list, d["name_post"])
        self.field_post = defaultdict(list, d["field_post"])
        self.phrase_post = defaultdict(list, d.get("phrase_post", {}))
        self.prefix_post = defaultdict(list, d.get("prefix_post", {}))
        self.dl, self.nl = d["dl"], d["nl"]
        # Recomputed rather than persisted: it is ~0.2s over 3,751 headings,
        # it keeps index.pkl files written before the definitions pass loadable,
        # and it cannot go stale against the docs it is derived from.
        self.head_tokens = [{t[:PREFIX_LEN] for t in tokenize(x["name"] or "")}
                            for x in self.docs]
        self.N = len(self.docs)
        self.avgdl = (sum(self.dl) / self.N) if self.N else 1
        self.avgnl = (sum(self.nl) / self.N) if self.N else 1
        return self


def build(corpus: str = CORPUS, path: str = INDEX_PATH) -> Index:
    docs = load_docs(corpus)
    idx = Index(docs)
    with open(path, "wb") as fh:
        pickle.dump(idx.to_dict(), fh, protocol=4)
    return idx


def load(path: str = INDEX_PATH, semantic: bool = True) -> Index:
    with open(path, "rb") as fh:
        ix = Index.from_dict(pickle.load(fh))
    if semantic:
        attach_semantic(ix)
    return ix


def attach_semantic(ix: Index) -> Index:
    """Attach the embedding pass if vectors have been built.

    Only the 6 MB vector file is read here. The model itself is loaded lazily
    on the first query, so importing the index stays instant for anything that
    does not search -- and a machine that never ran `semantic.py` keeps working
    lexically instead of failing.
    """
    import semantic as _semantic
    ix.semantic = _semantic.load(docs=ix.docs)
    return ix


if __name__ == "__main__":
    ix = build()
    kinds = Counter(d["kind"] for d in ix.docs)
    books = Counter(d["book"] for d in ix.docs)
    print(f"indexed {ix.N} documents, {len(ix.text_post)} terms -> {INDEX_PATH}")
    print("  kinds:", dict(kinds))
    for b, n in books.most_common():
        print(f"  {b[:44]:46} {n}")
