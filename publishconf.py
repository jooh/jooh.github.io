#!/usr/bin/env python
# -*- coding: utf-8 -*- #
from __future__ import unicode_literals

# This file is only used if you use `make publish` or
# explicitly specify it as your config file.

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from pelicanconf import *

# If your site is available via HTTPS, make sure SITEURL begins with https://
SITEURL = "https://www.johancarlin.com"
RELATIVE_URLS = False

FEED_ALL_ATOM = "feeds/all.atom.xml"
CATEGORY_FEED_ATOM = "feeds/{slug}.atom.xml"

DELETE_OUTPUT_DIRECTORY = False

PLUGINS = [*PLUGINS, "sitemap"]
SITEMAP = {
    "format": "xml",
    "priorities": {
        "articles": 0.8,
        "indexes": 0.5,
        "pages": 0.6,
    },
    "changefreqs": {
        "articles": "monthly",
        "indexes": "weekly",
        "pages": "monthly",
    },
    "exclude": [
        r"^tag/",
        r"^tags\.html$",
        r"^category/",
        r"^categories\.html$",
        r"^author/",
        r"^authors\.html$",
        r"^archives\.html$",
    ],
}

# Following items are often useful when publishing
DISQUS_SITENAME = "johancarlin"
TWITTER_USERNAME = "johancarlin"
