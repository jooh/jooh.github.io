"""Pelican plugin that pairs embedded notebook PNGs with pre-generated dark-mode variants."""

from __future__ import annotations

import re
from pathlib import Path

from pelican import signals

IMG_DATA_PNG_RE = re.compile(
    r'<img\b(?P<before>[^>]*?)\bsrc=(?P<quote>["\'])data:image/png;base64,[^"\']+(?P=quote)(?P<after>[^>]*?)/?>',
    re.IGNORECASE,
)


def _add_class(tag: str, cls: str) -> str:
    class_match = re.search(r'\bclass=(["\'])(.*?)\1', tag)
    if class_match:
        existing = class_match.group(2)
        if cls in existing.split():
            return tag
        return (
            tag[: class_match.start(2)]
            + f"{existing} {cls}".strip()
            + tag[class_match.end(2) :]
        )
    return tag.replace("<img", f'<img class="{cls}"', 1)


def _inject_dark_notebook_figures(instance) -> None:
    content = getattr(instance, "_content", None)
    slug = getattr(instance, "slug", None)
    if not content or not slug:
        return

    dark_dir = Path(instance.settings["PATH"]) / "images" / "nb-dark"
    if not (dark_dir / f"{slug}-0.png").is_file():
        return

    idx = 0

    def _replace(match: re.Match[str]) -> str:
        nonlocal idx
        dark_file = dark_dir / f"{slug}-{idx}.png"
        idx += 1
        if not dark_file.is_file():
            return match.group(0)
        light_tag = _add_class(match.group(0), "theme-img-light")
        dark_src_tag = (
            f"<img{match.group('before')}src=\"images/nb-dark/{dark_file.name}\""
            f"{match.group('after')}>"
        )
        dark_tag = _add_class(dark_src_tag, "theme-img-dark")
        return f"{light_tag}{dark_tag}"

    instance._content = IMG_DATA_PNG_RE.sub(_replace, content)


def register() -> None:
    signals.content_object_init.connect(_inject_dark_notebook_figures)
