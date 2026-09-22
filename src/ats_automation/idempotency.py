from __future__ import annotations

import re
import unicodedata


class IdentityError(ValueError):
    pass


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")


def canonical_job_key(
    source: str,
    source_job_id: str,
    employer: str,
    title: str,
    country: str,
) -> str:
    source_slug = slugify(source)
    if not source_slug:
        raise IdentityError("source is required")
    if source_job_id.strip():
        clean_id = source_job_id.strip()
        if not re.fullmatch(r"[A-Za-z0-9._-]+", clean_id):
            raise IdentityError("source_job_id contains unsupported characters")
        return f"{source_slug}:{clean_id}"

    components = [slugify(employer), slugify(title), slugify(country)]
    if any(not component for component in components):
        raise IdentityError(
            "employer, title and country are required when source_job_id is empty"
        )
    return "fingerprint:" + "|".join(components)

