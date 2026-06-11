from __future__ import annotations

import html
import re
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from html.parser import HTMLParser
from typing import Any

FED_BASE_URL = "https://www.federalreserve.gov"
FED_FEEDS = {
    "monetary_policy": "https://www.federalreserve.gov/feeds/press_monetary.xml",
    "speeches": "https://www.federalreserve.gov/feeds/speeches.xml",
    "testimony": "https://www.federalreserve.gov/feeds/testimony.xml",
}

HAWKISH_TERMS = [
    "inflation",
    "inflationary",
    "tightening",
    "restrictive",
    "overheating",
    "elevated",
    "firming",
    "raise rates",
    "higher rates",
    "price stability",
    "upside risks",
]

DOVISH_TERMS = [
    "unemployment",
    "weakness",
    "accommodative",
    "easing",
    "lower rates",
    "downside risks",
    "slack",
    "support growth",
    "maximum employment",
    "softening",
    "slowdown",
]

HAWKISH_ANCHOR = (
    "The central bank is concerned about elevated inflation, upside inflation risks, "
    "restrictive policy, tightening financial conditions, and higher interest rates."
)
DOVISH_ANCHOR = (
    "The central bank is concerned about unemployment, weaker growth, downside risks, "
    "policy easing, accommodation, and support for maximum employment."
)


class PolicyDocsError(RuntimeError):
    """Raised when Federal Reserve policy documents cannot be retrieved."""


class _TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "nav", "footer"}:
            self.skip_depth += 1
        if tag in {"p", "br", "h1", "h2", "h3", "li"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "nav", "footer"} and self.skip_depth:
            self.skip_depth -= 1
        if tag in {"p", "li"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self.skip_depth:
            self.parts.append(data)

    def text(self) -> str:
        raw = html.unescape(" ".join(self.parts))
        return re.sub(r"\s+", " ", raw).strip()


def _fetch_text(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "macro-ai-lab/0.1"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return response.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise PolicyDocsError(f"Federal Reserve HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise PolicyDocsError(f"Federal Reserve request failed: {exc.reason}") from exc


def _parse_date(value: str | None) -> str | None:
    if not value:
        return None
    match = re.search(r"(\d{4}-\d{2}-\d{2})", value)
    if match:
        return match.group(1)
    try:
        from email.utils import parsedate_to_datetime

        return parsedate_to_datetime(value).date().isoformat()
    except (TypeError, ValueError, IndexError):
        return None


def fed_feed_items(feed: str = "monetary_policy", limit: int = 20) -> list[dict[str, Any]]:
    """Fetch recent Federal Reserve RSS feed items."""
    url = FED_FEEDS.get(feed, feed)
    xml_text = _fetch_text(url)
    root = ET.fromstring(xml_text)
    items = []
    for item in root.findall(".//item")[: max(1, limit)]:
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        description = re.sub("<[^>]+>", " ", item.findtext("description") or "")
        items.append(
            {
                "title": html.unescape(title),
                "url": link,
                "published": _parse_date(item.findtext("pubDate")),
                "summary": re.sub(r"\s+", " ", html.unescape(description)).strip(),
                "feed": feed,
            }
        )
    return items


def search_fed_communications(
    query: str,
    feed: str = "all",
    limit: int = 10,
) -> dict[str, Any]:
    """Search recent Federal Reserve RSS items by keyword."""
    feeds = list(FED_FEEDS) if feed == "all" else [feed]
    terms = [term.lower() for term in re.findall(r"[A-Za-z0-9]+", query)]
    matches = []
    for feed_name in feeds:
        for item in fed_feed_items(feed_name, limit=50):
            haystack = f"{item['title']} {item['summary']}".lower()
            score = sum(term in haystack for term in terms)
            if score:
                matches.append({**item, "score": score})
    matches.sort(key=lambda row: (row["score"], row.get("published") or ""), reverse=True)
    return {"query": query, "items": matches[: max(1, limit)]}


def retrieve_fed_document(url: str, max_chars: int = 8000) -> dict[str, Any]:
    """Retrieve and clean a Federal Reserve HTML document."""
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc and parsed.netloc != "www.federalreserve.gov":
        raise PolicyDocsError("Only www.federalreserve.gov URLs are supported.")
    absolute_url = urllib.parse.urljoin(FED_BASE_URL, url)
    page = _fetch_text(absolute_url)
    extractor = _TextExtractor()
    extractor.feed(page)
    text = extractor.text()
    title_match = re.search(r"<title>(.*?)</title>", page, flags=re.IGNORECASE | re.DOTALL)
    title = re.sub(r"\s+", " ", html.unescape(title_match.group(1))).strip() if title_match else ""
    return {"url": absolute_url, "title": title, "text": text[:max_chars], "retrieved": date.today().isoformat()}


def compare_policy_language(documents: list[dict[str, str]], terms: list[str]) -> dict[str, Any]:
    """Count policy-language terms across provided documents."""
    rows = []
    for document in documents:
        text = document.get("text", "").lower()
        counts = {term: len(re.findall(rf"\b{re.escape(term.lower())}\b", text)) for term in terms}
        rows.append(
            {
                "title": document.get("title"),
                "url": document.get("url"),
                "counts": counts,
                "total": sum(counts.values()),
            }
        )
    return {"terms": terms, "documents": rows}


def _count_terms(text: str, terms: list[str]) -> int:
    return sum(len(re.findall(rf"\b{re.escape(term.lower())}\b", text)) for term in terms)


def _cosine_similarity(left: list[float], right: list[float]) -> float:
    numerator = sum(a * b for a, b in zip(left, right))
    left_norm = sum(value * value for value in left) ** 0.5
    right_norm = sum(value * value for value in right) ** 0.5
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)


def _embedding_scores(texts: list[str], model_name: str) -> tuple[list[float], str | None]:
    try:
        from sentence_transformers import SentenceTransformer  # type: ignore[import-not-found]
    except ImportError as exc:
        return [], f"sentence-transformers is not installed: {exc}"
    try:
        model = SentenceTransformer(model_name)
        vectors = model.encode([HAWKISH_ANCHOR, DOVISH_ANCHOR] + texts, normalize_embeddings=False)
    except Exception as exc:  # pragma: no cover - depends on optional model runtime
        return [], f"embedding model unavailable: {exc}"

    hawkish_vector = [float(value) for value in vectors[0]]
    dovish_vector = [float(value) for value in vectors[1]]
    scores = []
    for vector in vectors[2:]:
        doc_vector = [float(value) for value in vector]
        hawkish_similarity = _cosine_similarity(doc_vector, hawkish_vector)
        dovish_similarity = _cosine_similarity(doc_vector, dovish_vector)
        scores.append(hawkish_similarity - dovish_similarity)
    return scores, None


def _sentences(text: str) -> list[str]:
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]
    return sentences or [text.strip()]


def _lexical_policy_probabilities(text: str) -> dict[str, float]:
    lowered = text.lower()
    hawkish = _count_terms(lowered, HAWKISH_TERMS)
    dovish = _count_terms(lowered, DOVISH_TERMS)
    neutral = 1 if hawkish == 0 and dovish == 0 else 0
    total = hawkish + dovish + neutral
    if total == 0:
        return {"hawkish": 0.0, "dovish": 0.0, "neutral": 1.0}
    return {
        "hawkish": hawkish / total,
        "dovish": dovish / total,
        "neutral": neutral / total,
    }


def finbert_policy_sentiment(
    documents: list[dict[str, str]],
    model_name: str = "yiyanghkust/finbert-tone",
    max_chars: int = 4000,
    local_files_only: bool = False,
) -> dict[str, Any]:
    """Estimate sentence-level hawkish/dovish/neutral probabilities.

    When Hugging Face transformers and the requested FinBERT model are available,
    the function runs real text-classification inference. The finance-tone labels
    are mapped as Positive -> hawkish, Negative -> dovish, Neutral -> neutral.
    If the model cannot be loaded, a deterministic lexical fallback is returned
    with the issue recorded.
    """
    classifier = None
    issue = None
    try:
        from transformers import pipeline  # type: ignore[import-not-found]

        classifier = pipeline(
            "text-classification",
            model=model_name,
            tokenizer=model_name,
            top_k=None,
            local_files_only=local_files_only,
        )
    except Exception as exc:  # pragma: no cover - depends on optional model runtime
        issue = str(exc)

    rows = []
    shock_series = []
    for document in documents:
        text = (document.get("text", "") or "")[:max_chars]
        sentence_rows = []
        if classifier is not None:
            for sentence in _sentences(text):
                raw_result = classifier(sentence[:512])
                labels = raw_result[0] if raw_result and isinstance(raw_result[0], list) else raw_result
                probabilities = {"hawkish": 0.0, "dovish": 0.0, "neutral": 0.0}
                for item in labels:
                    label = str(item.get("label", "")).lower()
                    score = float(item.get("score", 0.0))
                    if "pos" in label:
                        probabilities["hawkish"] += score
                    elif "neg" in label:
                        probabilities["dovish"] += score
                    elif "neu" in label:
                        probabilities["neutral"] += score
                sentence_rows.append({"sentence": sentence, "probabilities": probabilities})
        else:
            for sentence in _sentences(text):
                sentence_rows.append(
                    {"sentence": sentence, "probabilities": _lexical_policy_probabilities(sentence)}
                )

        count = max(1, len(sentence_rows))
        probabilities = {
            key: sum(row["probabilities"][key] for row in sentence_rows) / count
            for key in ["hawkish", "dovish", "neutral"]
        }
        index_value = probabilities["hawkish"] - probabilities["dovish"]
        row = {
            "title": document.get("title"),
            "url": document.get("url"),
            "date": document.get("date") or document.get("published"),
            "probabilities": probabilities,
            "hawkish_dovish_index": index_value,
            "sentence_count": count,
            "method": "finbert_transformers" if classifier is not None else "lexical_fallback",
        }
        rows.append(row)
        if row["date"]:
            shock_series.append(
                {
                    "date": row["date"],
                    "value": index_value,
                    "title": row["title"],
                    "method": row["method"],
                }
            )

    return {
        "documents": rows,
        "shock_series": shock_series,
        "model": {
            "requested": model_name,
            "status": "ok" if classifier is not None else "fallback",
            "issue": issue,
            "label_mapping": {
                "positive": "hawkish",
                "negative": "dovish",
                "neutral": "neutral",
            },
        },
        "interpretation": (
            "The output is a communication-sentiment measurement. Treating it "
            "as an IV requires a separate relevance, exogeneity, and exclusion "
            "argument."
        ),
    }


def _lexical_vector(text: str) -> list[float]:
    lowered = text.lower()
    return [float(_count_terms(lowered, [term])) for term in [*HAWKISH_TERMS, *DOVISH_TERMS]]


def textual_policy_surprise(
    documents: list[dict[str, str]],
    use_embeddings: bool = False,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    max_chars: int = 6000,
) -> dict[str, Any]:
    """Compute adjacent-document cosine-distance textual surprise series."""
    texts = [(document.get("text", "") or "")[:max_chars] for document in documents]
    vectors: list[list[float]] = []
    issue = None
    method = "lexical_term_vector"
    if use_embeddings:
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore[import-not-found]

            model = SentenceTransformer(model_name)
            raw_vectors = model.encode(texts, normalize_embeddings=False)
            vectors = [[float(value) for value in vector] for vector in raw_vectors]
            method = "sentence_transformer_embedding"
        except Exception as exc:  # pragma: no cover - depends on optional model runtime
            issue = str(exc)
    if not vectors:
        vectors = [_lexical_vector(text) for text in texts]

    rows = []
    surprise_series = []
    previous_vector: list[float] | None = None
    for document, vector in zip(documents, vectors):
        if previous_vector is None:
            cosine_similarity = None
            surprise = 0.0
        else:
            cosine_similarity = _cosine_similarity(vector, previous_vector)
            surprise = 1.0 - cosine_similarity
        row = {
            "title": document.get("title"),
            "url": document.get("url"),
            "date": document.get("date") or document.get("published"),
            "cosine_similarity_to_previous": cosine_similarity,
            "textual_surprise": surprise,
            "method": method,
        }
        rows.append(row)
        if row["date"]:
            surprise_series.append(
                {
                    "date": row["date"],
                    "value": surprise,
                    "title": row["title"],
                    "method": method,
                }
            )
        previous_vector = vector

    return {
        "documents": rows,
        "surprise_series": surprise_series,
        "embedding": {
            "requested": use_embeddings,
            "model_name": model_name if use_embeddings else None,
            "status": "ok" if use_embeddings and issue is None else "fallback" if issue else "not_used",
            "issue": issue,
        },
        "interpretation": (
            "Textual surprise is the cosine distance from the previous policy "
            "document. It can be aligned as an external instrument for LP-IV, "
            "but causal interpretation requires an exclusion restriction."
        ),
    }


def hawkish_dovish_index(
    documents: list[dict[str, str]],
    use_embeddings: bool = False,
    model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    max_chars: int = 6000,
) -> dict[str, Any]:
    """Compute a hawkish-dovish communication index for policy documents.

    The default lexical score is deterministic and offline. When
    `use_embeddings=True`, the function attempts to use Sentence-BERT style
    embeddings through the optional `sentence-transformers` package. If the
    embedding model is unavailable, the lexical score remains available and the
    result records the issue.
    """
    texts = [(document.get("text", "") or "")[:max_chars] for document in documents]
    embedding_scores: list[float] = []
    embedding_issue = None
    if use_embeddings:
        embedding_scores, embedding_issue = _embedding_scores(texts, model_name=model_name)

    rows = []
    shock_series = []
    for index, (document, raw_text) in enumerate(zip(documents, texts)):
        text = raw_text.lower()
        hawkish_count = _count_terms(text, HAWKISH_TERMS)
        dovish_count = _count_terms(text, DOVISH_TERMS)
        total = hawkish_count + dovish_count
        lexical_index = (hawkish_count - dovish_count) / total if total else 0.0
        embedding_index = embedding_scores[index] if index < len(embedding_scores) else None
        composite_index = embedding_index if embedding_index is not None else lexical_index
        row = {
            "title": document.get("title"),
            "url": document.get("url"),
            "date": document.get("date") or document.get("published"),
            "hawkish_count": hawkish_count,
            "dovish_count": dovish_count,
            "lexical_hawkish_index": lexical_index,
            "embedding_hawkish_index": embedding_index,
            "hawkish_dovish_index": composite_index,
            "method": "sentence_bert_embedding" if embedding_index is not None else "lexical_terms",
        }
        rows.append(row)
        if row["date"]:
            shock_series.append(
                {
                    "date": row["date"],
                    "value": composite_index,
                    "title": row["title"],
                    "method": row["method"],
                }
            )

    return {
        "documents": rows,
        "shock_series": shock_series,
        "lexical_terms": {"hawkish": HAWKISH_TERMS, "dovish": DOVISH_TERMS},
        "embedding": {
            "requested": use_embeddings,
            "model_name": model_name if use_embeddings else None,
            "status": "ok" if use_embeddings and not embedding_issue else "not_used" if not use_embeddings else "unavailable",
            "issue": embedding_issue,
        },
        "interpretation": (
            "Positive values are more hawkish and negative values are more dovish. "
            "The shock_series output can be aligned with macro outcomes for local projections, "
            "but causal use still requires an identification strategy."
        ),
    }
