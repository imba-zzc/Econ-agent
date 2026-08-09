from __future__ import annotations

import html
import json
import math
import os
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


def _auto_hf_device(device: int | None = None) -> tuple[int, str]:
    if device is not None:
        return device, "explicit"
    try:
        import torch  # type: ignore[import-not-found]

        if torch.cuda.is_available():
            return 0, "cuda"
    except Exception:
        pass
    return -1, "cpu"


def _json_post(url: str, payload: dict[str, Any], headers: dict[str, str], timeout: int = 45) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", **headers},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise PolicyDocsError(f"Cloud text API HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise PolicyDocsError(f"Cloud text API request failed: {exc.reason}") from exc
    except json.JSONDecodeError as exc:
        raise PolicyDocsError("Cloud text API returned a non-JSON response.") from exc


def _json_from_text(text: str) -> dict[str, Any]:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise
        return json.loads(match.group(0))


def _normalize_probabilities(payload: dict[str, Any]) -> dict[str, float]:
    raw = {
        "hawkish": float(payload.get("hawkish", 0.0)),
        "dovish": float(payload.get("dovish", 0.0)),
        "neutral": float(payload.get("neutral", 0.0)),
    }
    total = sum(max(0.0, value) for value in raw.values())
    if math.isclose(total, 0.0, abs_tol=1e-12):
        return {"hawkish": 0.0, "dovish": 0.0, "neutral": 1.0}
    return {key: max(0.0, value) / total for key, value in raw.items()}


def _cloud_policy_probabilities(
    text: str,
    provider: str | None,
    model_name: str | None,
) -> tuple[dict[str, float] | None, dict[str, Any]]:
    provider_key = (provider or "").lower()
    if provider_key in {"", "none", "local"}:
        return None, {"status": "not_requested"}
    prompt = (
        "Score this central-bank communication text as JSON only with numeric "
        "probabilities hawkish, dovish, and neutral that sum to one.\n\n"
        f"Text:\n{text[:3000]}"
    )
    try:
        if provider_key == "openai":
            api_key = os.environ.get("OPENAI_API_KEY")
            if not api_key:
                return None, {"status": "unavailable", "provider": provider_key, "issue": "OPENAI_API_KEY is not set"}
            model = model_name or os.environ.get("OPENAI_TEXT_MODEL", "gpt-5")
            response = _json_post(
                "https://api.openai.com/v1/responses",
                {"model": model, "input": prompt},
                {"Authorization": f"Bearer {api_key}"},
            )
            output_text = "".join(
                content.get("text", "")
                for item in response.get("output", [])
                for content in item.get("content", [])
                if isinstance(content, dict)
            )
            return _normalize_probabilities(_json_from_text(output_text)), {"status": "ok", "provider": provider_key, "model": model}
        if provider_key == "gemini":
            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key:
                return None, {"status": "unavailable", "provider": provider_key, "issue": "GEMINI_API_KEY is not set"}
            model = model_name or os.environ.get("GEMINI_TEXT_MODEL", "gemini-1.5-flash")
            response = _json_post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}",
                {"contents": [{"parts": [{"text": prompt}]}]},
                {},
            )
            output_text = "".join(
                part.get("text", "")
                for candidate in response.get("candidates", [])
                for part in candidate.get("content", {}).get("parts", [])
                if isinstance(part, dict)
            )
            return _normalize_probabilities(_json_from_text(output_text)), {"status": "ok", "provider": provider_key, "model": model}
        if provider_key == "anthropic":
            api_key = os.environ.get("ANTHROPIC_API_KEY")
            if not api_key:
                return None, {"status": "unavailable", "provider": provider_key, "issue": "ANTHROPIC_API_KEY is not set"}
            model = model_name or os.environ.get("ANTHROPIC_TEXT_MODEL", "claude-3-5-haiku-latest")
            response = _json_post(
                "https://api.anthropic.com/v1/messages",
                {
                    "model": model,
                    "max_tokens": 200,
                    "messages": [{"role": "user", "content": prompt}],
                },
                {"x-api-key": api_key, "anthropic-version": "2023-06-01"},
            )
            output_text = "".join(
                content.get("text", "")
                for content in response.get("content", [])
                if isinstance(content, dict)
            )
            return _normalize_probabilities(_json_from_text(output_text)), {"status": "ok", "provider": provider_key, "model": model}
    except Exception as exc:
        return None, {"status": "unavailable", "provider": provider_key, "issue": str(exc)}
    return None, {"status": "unavailable", "provider": provider_key, "issue": "unsupported cloud provider"}


def _cloud_embedding_vectors(
    texts: list[str],
    provider: str | None,
    model_name: str | None,
) -> tuple[list[list[float]], dict[str, Any]]:
    provider_key = (provider or "").lower()
    if provider_key in {"", "none", "local"}:
        return [], {"status": "not_requested"}
    try:
        if provider_key == "openai":
            api_key = os.environ.get("OPENAI_API_KEY")
            if not api_key:
                return [], {"status": "unavailable", "provider": provider_key, "issue": "OPENAI_API_KEY is not set"}
            model = model_name or os.environ.get("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
            response = _json_post(
                "https://api.openai.com/v1/embeddings",
                {"model": model, "input": texts},
                {"Authorization": f"Bearer {api_key}"},
            )
            vectors = [
                [float(value) for value in row.get("embedding", [])]
                for row in sorted(response.get("data", []), key=lambda item: item.get("index", 0))
            ]
            return vectors, {"status": "ok", "provider": provider_key, "model": model}
        if provider_key == "gemini":
            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key:
                return [], {"status": "unavailable", "provider": provider_key, "issue": "GEMINI_API_KEY is not set"}
            model = model_name or os.environ.get("GEMINI_EMBEDDING_MODEL", "text-embedding-004")
            response = _json_post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:batchEmbedContents?key={api_key}",
                {
                    "requests": [
                        {"model": f"models/{model}", "content": {"parts": [{"text": text}]}}
                        for text in texts
                    ]
                },
                {},
            )
            vectors = [
                [float(value) for value in row.get("values", [])]
                for row in response.get("embeddings", [])
            ]
            return vectors, {"status": "ok", "provider": provider_key, "model": model}
        if provider_key == "anthropic":
            vectors = []
            statuses = []
            for text in texts:
                probabilities, status = _cloud_policy_probabilities(text, provider_key, model_name)
                statuses.append(status)
                if probabilities is None:
                    return [], status
                vectors.append([probabilities["hawkish"], probabilities["dovish"], probabilities["neutral"]])
            return vectors, {"status": "ok", "provider": provider_key, "model": model_name, "mode": "llm_sentiment_vector", "calls": statuses}
    except Exception as exc:
        return [], {"status": "unavailable", "provider": provider_key, "issue": str(exc)}
    return [], {"status": "unavailable", "provider": provider_key, "issue": "unsupported cloud provider"}


def finbert_policy_sentiment(
    documents: list[dict[str, str]],
    model_name: str = "yiyanghkust/finbert-tone",
    max_chars: int = 4000,
    local_files_only: bool = False,
    device: int | None = None,
    cloud_provider: str | None = None,
    cloud_model: str | None = None,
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
    resolved_device, device_source = _auto_hf_device(device)
    try:
        from transformers import pipeline  # type: ignore[import-not-found]

        classifier = pipeline(
            "text-classification",
            model=model_name,
            tokenizer=model_name,
            top_k=None,
            local_files_only=local_files_only,
            device=resolved_device,
        )
    except Exception as exc:  # pragma: no cover - depends on optional model runtime
        issue = str(exc)

    rows = []
    shock_series = []
    cloud_statuses = []
    for document in documents:
        text = (document.get("text", "") or "")[:max_chars]
        sentence_rows = []
        method = "finbert_transformers" if classifier is not None else "lexical_fallback"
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
        elif cloud_provider:
            probabilities, cloud_status = _cloud_policy_probabilities(text, cloud_provider, cloud_model)
            cloud_statuses.append(cloud_status)
            if probabilities is not None:
                method = f"cloud_llm_{cloud_status.get('provider')}"
                sentence_rows.append({"sentence": text, "probabilities": probabilities})
        else:
            for sentence in _sentences(text):
                sentence_rows.append(
                    {"sentence": sentence, "probabilities": _lexical_policy_probabilities(sentence)}
                )
        if not sentence_rows:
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
            "method": method,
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
            "status": "ok"
            if classifier is not None
            else "cloud"
            if any(status.get("status") == "ok" for status in cloud_statuses)
            else "fallback",
            "issue": issue,
            "device": resolved_device,
            "device_source": device_source,
            "cloud": {
                "provider": cloud_provider,
                "model": cloud_model,
                "statuses": cloud_statuses,
            },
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
    cloud_provider: str | None = None,
    cloud_model: str | None = None,
) -> dict[str, Any]:
    """Compute adjacent-document cosine-distance textual surprise series."""
    texts = [(document.get("text", "") or "")[:max_chars] for document in documents]
    vectors: list[list[float]] = []
    issue = None
    method = "lexical_term_vector"
    cloud_status: dict[str, Any] = {"status": "not_requested"}
    if use_embeddings:
        try:
            from sentence_transformers import SentenceTransformer  # type: ignore[import-not-found]

            model = SentenceTransformer(model_name)
            raw_vectors = model.encode(texts, normalize_embeddings=False)
            vectors = [[float(value) for value in vector] for vector in raw_vectors]
            method = "sentence_transformer_embedding"
        except Exception as exc:  # pragma: no cover - depends on optional model runtime
            issue = str(exc)
    if not vectors and cloud_provider:
        vectors, cloud_status = _cloud_embedding_vectors(texts, cloud_provider, cloud_model)
        if vectors:
            method = f"cloud_embedding_{cloud_status.get('provider')}"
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
            "status": "ok"
            if use_embeddings and issue is None
            else "cloud"
            if cloud_status.get("status") == "ok"
            else "fallback"
            if issue or cloud_provider
            else "not_used",
            "issue": issue,
            "cloud": cloud_status,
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
    cloud_provider: str | None = None,
    cloud_model: str | None = None,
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
    embedding_status = "not_used" if not use_embeddings else "unavailable"
    cloud_status: dict[str, Any] = {"status": "not_requested"}
    if use_embeddings:
        embedding_scores, embedding_issue = _embedding_scores(texts, model_name=model_name)
        embedding_status = "ok" if embedding_scores else "unavailable"
        if not embedding_scores and cloud_provider:
            vectors, cloud_status = _cloud_embedding_vectors(
                [HAWKISH_ANCHOR, DOVISH_ANCHOR] + texts,
                cloud_provider,
                cloud_model,
            )
            if len(vectors) == len(texts) + 2:
                hawkish_vector = vectors[0]
                dovish_vector = vectors[1]
                embedding_scores = [
                    _cosine_similarity(vector, hawkish_vector) - _cosine_similarity(vector, dovish_vector)
                    for vector in vectors[2:]
                ]
                embedding_status = "cloud"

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
            "status": embedding_status,
            "issue": embedding_issue,
            "cloud": cloud_status,
        },
        "interpretation": (
            "Positive values are more hawkish and negative values are more dovish. "
            "The shock_series output can be aligned with macro outcomes for local projections, "
            "but causal use still requires an identification strategy."
        ),
    }
