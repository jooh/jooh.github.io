#!/usr/bin/env python
# -*- coding: utf-8 -*- #
from __future__ import unicode_literals

import subprocess
from pathlib import Path

from nbconvert.exporters import HTMLExporter
from pelican_jupyter import markup as nb_markup
from pymdownx.superfences import fence_div_format

IGNORE_FILES = [".ipynb_checkpoints"]
AUTHOR = "Johan Carlin"
SITENAME = "Johan Carlin"
SITEURL = ""
DEFAULT_DATE_FORMAT = "%d %B %Y"
USE_FOLDER_AS_CATEGORY = True
DEFAULT_DATE = "fs"
THEME = "./pelican-themes/pelican-bootstrap3"
THEME_TEMPLATES_OVERRIDES = ["templates"]
SHOW_ARTICLE_AUTHOR = True
SHOW_DATE_MODIFIED = True
# could be fun
# SITELOGO = 'TODO.png'
# or BANNER
BOOTSTRAP_THEME = "lumen"
PLUGIN_PATHS = [
    str(Path(__file__).resolve().parent / "pelican-plugins"),
    str(Path(__file__).resolve().parent / "plugins"),
]
PLUGINS = ["pelican_gist", nb_markup, "dark_figures"]
MARKUP = ("md", "ipynb")
MARKDOWN = {
    "extension_configs": {
        "markdown.extensions.codehilite": {"css_class": "highlight"},
        "markdown.extensions.extra": {},
        "markdown.extensions.meta": {},
        "pymdownx.superfences": {
            "custom_fences": [
                {"name": "mermaid", "class": "mermaid", "format": fence_div_format}
            ]
        },
    },
    "output_format": "html5",
}
PYGMENTS_STYLE = "solarizedlight"
ABOUT_ME = "I am a software developer based in Stockholm, Sweden. I was once a neuroscientist."
AVATAR = "images/brain.png"
DISPLAY_TAGS_ON_SIDEBAR = False

PATH = "content"

TIMEZONE = "Europe/London"

DEFAULT_LANG = "en"

# Feed generation is usually not desired when developing
FEED_ALL_ATOM = None
CATEGORY_FEED_ATOM = None
TRANSLATION_FEED_ATOM = None
AUTHOR_FEED_ATOM = None
AUTHOR_FEED_RSS = None

def _gettext(text: str) -> str:
    return text

JINJA_ENVIRONMENT = {
    "extensions": ["jinja2.ext.i18n"],
}
JINJA_GLOBALS = {"gettext": _gettext}

def _git_commit_hash() -> str:
    try:
        return (
            subprocess.check_output(["git", "rev-parse", "--short", "HEAD"])
            .decode("utf-8")
            .strip()
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"

GIT_COMMIT_HASH = _git_commit_hash()
GITHUB_REPO_URL = "https://github.com/jooh/jooh.github.io"
GIT_COMMIT_URL = f"{GITHUB_REPO_URL}/commit/{GIT_COMMIT_HASH}"

# Blogroll
LINKS = (
    ("code", "https://github.com/jooh"),
    ("rants", "https://bsky.app/profile/johancarlin.com"),
    ("publications", "https://scholar.google.com/citations?user=hybIdeIAAAAJ"),
)

DISPLAY_CATEGORIES_ON_MENU = False
MENUITEMS = (
    ("Blog", "/"),
    ("devcontainer-rs", "/devcontainer-rs/"),
)

# Social widget
SOCIAL = ()

DEFAULT_PAGINATION = False

# Uncomment following line if you want document-relative URLs when developing
RELATIVE_URLS = True

# necessary to get ipynb to render properly
# typogrify beaks mathjax
TYPOGRIFY = False
# IPYNB_FIX_CSS = True
IPYNB_SKIP_CSS = False
IPYNB_EXPORT_TEMPLATE = str(
    Path(HTMLExporter().template_paths[0]) / "index.html.j2"
)

CUSTOM_CSS = f"custom.css?v={GIT_COMMIT_HASH}"
PYGMENTS_THEME_CSS = f"pygments-theme.css?v={GIT_COMMIT_HASH}"

ARTICLE_EXCLUDES = ["extra"]
PAGE_EXCLUDES = ["extra"]

STATIC_PATHS = [
    "extra/site-brand",
    "extra/CNAME",
    "extra/favicon.ico",
    "extra/robots.txt",
    "images",
    "extra/custom.css",
    "extra/pygments-theme.css",
    "extra/admin/index.html",
    "extra/admin/config.yml",
    "extra/vendor/mermaid",
]
EXTRA_PATH_METADATA = {
    "extra/CNAME": {"path": "CNAME"},
    "extra/favicon.ico": {"path": "favicon.ico"},
    "extra/robots.txt": {"path": "robots.txt"},
    "extra/custom.css": {"path": "custom.css"},
    "extra/pygments-theme.css": {"path": "pygments-theme.css"},
    "extra/admin/index.html": {"path": "admin/index.html"},
    "extra/admin/config.yml": {"path": "admin/config.yml"},
}
