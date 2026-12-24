from __future__ import annotations

import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest


@pytest.fixture(scope="module")
def published_site_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    repo_root = Path(__file__).resolve().parents[1]
    output_dir = tmp_path_factory.mktemp("pelican-seo-publish")
    subprocess.run(
        [
            "make",
            "publish",
            "USE_UV=1",
            f"OUTPUTDIR={output_dir}",
        ],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    )
    return output_dir


def test_homepage_canonical_and_meta(published_site_dir: Path) -> None:
    index_html = (published_site_dir / "index.html").read_text(encoding="utf-8")
    assert '<link rel="canonical" href="https://www.johancarlin.com/">' in index_html
    assert '<meta name="description"' in index_html
    assert "UA-33066815-1" not in index_html


def test_taxonomy_and_archive_pages_have_canonical_and_noindex(
    published_site_dir: Path,
) -> None:
    expected_pages = [
        ("tags.html", "https://www.johancarlin.com/tags.html"),
        ("categories.html", "https://www.johancarlin.com/categories.html"),
        ("authors.html", "https://www.johancarlin.com/authors.html"),
        ("archives.html", "https://www.johancarlin.com/archives.html"),
        ("category/blog.html", "https://www.johancarlin.com/category/blog.html"),
        ("tag/gwp.html", "https://www.johancarlin.com/tag/gwp.html"),
    ]
    for rel_path, expected_canonical in expected_pages:
        html = (published_site_dir / rel_path).read_text(encoding="utf-8")
        assert '<meta name="robots" content="noindex, follow" />' in html, rel_path
        assert f'<link rel="canonical" href="{expected_canonical}">' in html, rel_path


def test_robots_txt(published_site_dir: Path) -> None:
    robots = (published_site_dir / "robots.txt").read_text(encoding="utf-8")
    assert "Disallow: /admin/" in robots
    assert "Sitemap: https://www.johancarlin.com/sitemap.xml" in robots


def test_sitemap_xml_contains_canonical_content_only(
    published_site_dir: Path,
) -> None:
    sitemap_path = published_site_dir / "sitemap.xml"
    assert sitemap_path.is_file()

    root = ET.fromstring(sitemap_path.read_text(encoding="utf-8"))
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text for el in root.findall("sm:url/sm:loc", ns) if el.text]

    assert "https://www.johancarlin.com/" in locs
    assert any(loc.endswith(".html") for loc in locs)
    for loc in locs:
        assert loc.startswith("https://www.johancarlin.com/")
        assert "/tag/" not in loc
        assert "/category/" not in loc
        assert "/author/" not in loc
        assert not loc.endswith(
            ("/tags.html", "/categories.html", "/authors.html", "/archives.html")
        )
