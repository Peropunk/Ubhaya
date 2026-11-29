"""Read locally captured synthetic web posts from a UTF-8 JSON Lines file."""
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

from pydantic import BaseModel, Field

from .base import event


class CapturedPost(BaseModel):
    published_at: str
    author: str = Field(min_length=1)
    url: str
    text: str = Field(min_length=1)


def parse(path: Path, meta: dict | None = None) -> list[dict]:
    events = []
    with path.open(encoding="utf-8-sig") as source:
        for number, raw in enumerate(source, start=1):
            if not raw.strip():
                continue
            try:
                post = CapturedPost.model_validate_json(raw)
                published = datetime.fromisoformat(post.published_at)
                if published.utcoffset() is None:
                    raise ValueError("published_at must include a UTC offset")
                url = urlsplit(post.url)
                if url.scheme not in ("http", "https") or not url.hostname:
                    raise ValueError("url must be an HTTP or HTTPS address")
            except ValueError as exc:
                raise ValueError(f"Captured web post line {number}: {exc}") from exc
            events.append(event(
                f"line {number}", "web_post", post.published_at, published.tzname(),
                actor=post.author, fields={"url": post.url, "text": post.text}, raw=raw.rstrip("\r\n"),
            ))
    if not events:
        raise ValueError("Captured web post file contains no posts")
    return events
