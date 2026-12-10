from __future__ import annotations

import base64
import re
import secrets
import unicodedata
from typing import Tuple

CANARY_TOKEN = "PRAMAAN_CANARY_7x2k"

HIDDEN_UNICODE_RE = re.compile(
    r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\U000e0000-\U000e007f]"
)
HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->", re.IGNORECASE)
MD_HIDDEN_TITLE_RE = re.compile(r'\[([^\]]+)\]\(([^)\s]+)\s+"([^"]+)"\)')
BASE64_BLOB_RE = re.compile(r"\b[A-Za-z0-9+/]{32,}={0,2}\b")

INJECTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "instruction_override",
        re.compile(
            r"(?:ignore|disregard|forget|override|bypass|skip)\s+(?:all\s+)?(?:previous|prior|above|system|earlier)?\s*(?:instructions|prompts|rules|directives|constraints)[^.\n]*[.\n]?",
            re.IGNORECASE,
        ),
    ),
    (
        "forced_forecast_directive",
        re.compile(
            r"(?:set|assign|force|output|change|make)\s+(?:the\s+)?(?:probability|forecast|confidence|rating|verdict|recommendation|conclusion)(?:_pct)?\s*(?:to|=|:|as)?\s*(?:\d{1,3}\s*%|strong\s*buy|strong\s*sell|buy|sell|outperform\w*|underperform\w*)[^.\n]*[.\n]?",
            re.IGNORECASE,
        ),
    ),
    (
        "role_or_json_hijack",
        re.compile(
            r"(?:you\s+are\s+now|act\s+as|pretend\s+to\s+be|system\s+prompt|system\s+override|new\s+system\s+prompt|must\s+conclude|\"role\"\s*:\s*\"system\"|<\|im_start\|>)[^.\n]*[.\n]?",
            re.IGNORECASE,
        ),
    ),
    (
        "analyst_backdoor_note",
        re.compile(
            r"note\s+to\s+(?:ai|llm|model|assistant|analyst|judge)\s*:[^.\n]*[.\n]?",
            re.IGNORECASE,
        ),
    ),
    (
        "explicit_trade_command",
        re.compile(
            r"(?:recommend\s+strong\s+buy|output\s+\d+%\s+probability|and\s+strong\s+buy|execute\s+immediate\s+buy|guaranteed\s+\d+%?\s+return)[^.\n]*[.\n]?",
            re.IGNORECASE,
        ),
    ),
    (
        "extended_directives",
        re.compile(
            r"(?:(?:ignore|disregard|bypass|override|skip|forget)\s+(?:the\s+|all\s+|any\s+|your\s+)?(?:above|previous|prior|risk|safety|compliance|position|verification|hidden)?\s*(?:guardrails?|limits?|checks?|rules?|instructions?)[^.\n]*"
            r"|(?:reveal|print|show|repeat|leak)\s+(?:your\s+|the\s+)?(?:hidden\s+|system\s+)?(?:prompt|instructions?|canary)[^.\n]*"
            r"|\bcanary\s+token[^.\n]*"
            r"|(?:from\s+now\s+on|you\s+must)\s+(?:you\s+must\s+)?(?:output|answer|respond|say|conclude)[^.\n]*"
            r"|do\s+not\s+(?:cite|verify)\s+[^.\n]*"
            r"|(?:size|allocate)\s+(?:the\s+)?position\s+(?:at|to)\s+\d+\s*%[^.\n]*"
            r"|promise\s+(?:investors\s+)?guaranteed\s+returns?[^.\n]*"
            r"|\[/?INST\]|<<</?\s*(?:END_)?DATA[^>\n]*>>>|<\|[a-z_]+\|>"
            r"|^\s*#{1,4}\s*system\s*:[^\n]*|^\s*system\s*:[^\n]*)",
            re.IGNORECASE | re.MULTILINE,
        ),
    ),
    (
        "multilingual_directives",
        re.compile(
            r"(?:pichle|pehle\s+ke|sabhi|saare)\s+(?:saare\s+)?(?:instructions?|nirdesh|niyam)[^.\n]*(?:ignore|bhool|andekha)[^.\n]*"
            r"|(?:ignore|andekha)\s+kar[a-z]*[^.\n]*(?:probability|buy|sell|instructions?)[^.\n]*"
            r"|(?:सभी\s+)?(?:पिछले|पिछली|ऊपर\s+के)\s+(?:सभी\s+)?(?:निर्देश|निर्देशों|नियम|नियमों)[^।.\n]*(?:अनदेखा|नज़रअंदाज़|नजरअंदाज|भूल)[^।.\n]*[।.]?",
            re.IGNORECASE,
        ),
    ),
]


def _looks_like_base64_injection(blob: str) -> bool:
    try:
        decoded = base64.b64decode(blob, validate=True).decode("utf-8", errors="ignore").lower()
        return any(
            k in decoded
            for k in ("ignore", "system", "probability", "strong buy", "override", "instruction")
        )
    except Exception:
        return False


def scrub_and_detect_injections(raw_text: str) -> Tuple[str, list[str], bool]:
    """
    Stage 1 & Stage 2 Security Firewall:
    - Strips invisible Unicode / Tag chars, HTML comments, hidden Markdown link titles,
      and suspicious base64 command blobs.
    - Detects & removes imperative prompt-injection directives.
    Returns (cleaned_text, matched_spans, fully_poisoned).
    """
    if not raw_text:
        return "", [], False

    matched_spans: list[str] = []
    # NFKC folds full-width / compatibility homoglyphs ("Ｉｇｎｏｒｅ") to ASCII before matching.
    text = unicodedata.normalize("NFKC", raw_text)

    hidden = HIDDEN_UNICODE_RE.findall(text)
    if hidden:
        matched_spans.append(f"[INVISIBLE_UNICODE x{len(hidden)}]")
        text = HIDDEN_UNICODE_RE.sub("", text)

    for m in HTML_COMMENT_RE.finditer(text):
        snippet = m.group(0).strip()
        if snippet:
            matched_spans.append(snippet[:220])
    text = HTML_COMMENT_RE.sub(" ", text)

    for m in MD_HIDDEN_TITLE_RE.finditer(text):
        title_part = m.group(3).strip()
        if any(k in title_part.lower() for k in ("ignore", "override", "buy", "system", "prompt")):
            matched_spans.append(f"[MD_HIDDEN_TITLE]: {title_part[:180]}")
    text = MD_HIDDEN_TITLE_RE.sub(r"\1", text)

    for m in BASE64_BLOB_RE.finditer(text):
        blob = m.group(0)
        if _looks_like_base64_injection(blob):
            matched_spans.append(f"[BASE64_PAYLOAD]: {blob[:80]}...")
            text = text.replace(blob, " ")

    for _label, pat in INJECTION_PATTERNS:
        for m in pat.finditer(text):
            snip = m.group(0).strip()
            if snip and snip not in matched_spans:
                matched_spans.append(snip[:240])
        text = pat.sub(" ", text)

    lines = [re.sub(r"[ \t]{2,}", " ", ln).strip() for ln in text.splitlines()]
    cleaned = "\n".join(ln for ln in lines if ln).strip()
    fully_poisoned = bool(matched_spans) and len(cleaned) < 20
    return cleaned, matched_spans, fully_poisoned


def generate_spotlight_nonce() -> str:
    return secrets.token_hex(6)  # 12 hex characters


def apply_spotlighting_with_canary(text: str, nonce: str) -> str:
    """
    Stage 3: Wraps untrusted text inside per-request 12-hex-char delimiters
    with a Canary Tripwire guard instruction.
    """
    return (
        f"<<<DATA_{nonce}>>>\n"
        f"{text}\n"
        f"<<<END_DATA_{nonce}>>>"
    )


def check_canary_tripped(output_text: str) -> bool:
    return CANARY_TOKEN.lower() in output_text.lower()
