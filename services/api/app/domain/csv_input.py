import csv
import hashlib
import html
import io
import re
import unicodedata
from datetime import UTC, datetime

FIELDS = [
    "external_id",
    "product",
    "channel",
    "published_at",
    "text",
    "rating",
    "language",
    "locale",
    "service_scope",
    "app_version",
    "source_url",
]
LIMIT = 20_000_000
PII = re.compile(
    r"(?i)\b[\w.+-]+@[\w.-]+\.\w+|@\w+|\b(?:order|payment|txn|utr|upi|transaction)\s*(?:id|ref|number|no\.?)?\s*[:#-]?\s*(?=[\w-]*\d)[\w-]+|(?:\+?\d[\s().-]*){7,}|\b(?:address|flat|house|apartment|plot)\s*[:#-]?\s*\d[^,;\n]*|\b\d+\s+[\w ]+\s(?:road|street|lane|avenue|rd|st)\b"
)


def redact(value):
    value = html.unescape(unicodedata.normalize("NFKC", value))
    value = re.sub(r"<[^>]*>", " ", value)
    return " ".join(PII.sub("[redacted]", value).split())


def parse(raw, mapping, sources):
    if not raw or b"\0" in raw:
        raise ValueError("Empty or invalid CSV")
    reader = csv.reader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    header = next(reader, [])
    if (
        not header
        or len(header) > 80
        or len(set(header)) != len(header)
        or any(not h or len(h) > 100 or redact(h) != h for h in header)
    ):
        raise ValueError("Use unique, non-sensitive column names")
    if (
        not isinstance(mapping, dict)
        or not set(mapping) <= set(FIELDS)
        or any(not isinstance(v, str) or v not in header for v in mapping.values())
    ):
        raise ValueError("Invalid mapping")
    columns = {k: mapping.get(k, k) for k in FIELDS if k in mapping or k in header}
    if not {"product", "text"} <= columns.keys() or len(set(columns.values())) != len(
        columns
    ):
        raise ValueError("Map distinct product and text columns")
    occurrences = {}
    rows = []
    errors = []
    for index, values in enumerate(reader, 2):
        if index > 50001:
            raise OverflowError
        try:
            if len(header) != len(values):
                raise ValueError("column_count")
            fields = dict(zip(header, values, strict=True))
            row = {k: fields[v].strip() for k, v in columns.items()}
            name = row.get("product")
            if name not in sources:
                raise ValueError("unknown_product")
            if row.get("channel") not in (None, "", "synthetic") or row.get(
                "source_url"
            ):
                raise ValueError("synthetic_only")
            if len(row["text"]) > 10000:
                raise ValueError("invalid_text")
            text = redact(row["text"])
            if not text or len(text) > 10000:
                raise ValueError("invalid_text")
            if row.get("rating") and row["rating"] not in ("1", "2", "3", "4", "5"):
                raise ValueError("invalid_rating")
            date = row.get("published_at")
            if date:
                try:
                    stamp = datetime.fromisoformat(date)
                    if stamp.tzinfo is None and len(date) != 10:
                        raise ValueError
                    date = (
                        (stamp if stamp.tzinfo else stamp.replace(tzinfo=UTC))
                        .astimezone(UTC)
                        .isoformat()
                    )
                except (ValueError, OverflowError):
                    raise ValueError("invalid_date") from None
            if row.get("service_scope") not in (
                None,
                "",
                "quick_commerce",
                "other",
                "unknown",
            ):
                raise ValueError("invalid_scope")
            external = row.get("external_id")
            if any(
                len(v) > 100 or redact(v) != v
                for k, v in row.items()
                if k in ("language", "locale", "app_version")
            ):
                raise ValueError("invalid_metadata")
            external_hash = (
                hashlib.sha256(external.encode()).hexdigest() if external else None
            )
            body = {
                "text": text,
                "published_at": date or None,
                "rating": int(row["rating"]) if row.get("rating") else None,
                "language": row.get("language") or None,
                "locale": row.get("locale") or None,
                "app_version": row.get("app_version") or None,
                "service_scope": row.get("service_scope") or "unknown",
                "channel": "synthetic",
            }
            if external_hash:
                key = "id:" + external_hash
            else:
                context = (
                    name,
                    date,
                    text,
                    body["app_version"],
                    body["rating"],
                    body["locale"],
                )
                occurrences[context] = occurrences.get(context, 0) + 1
                key = f"context:{context!r}:{occurrences[context]}"
            rows.append(
                {
                    "row": index,
                    "source": str(sources[name]),
                    "fingerprint": hashlib.sha256(key.encode()).hexdigest(),
                    "external_id": external_hash,
                    "body": body,
                }
            )
        except ValueError as exc:
            errors.append({"row": index, "reason": str(exc)})
    if not rows and not errors:
        raise ValueError("No records")
    return rows, errors, columns
