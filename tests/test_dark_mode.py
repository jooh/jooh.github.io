from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from bs4 import BeautifulSoup


@pytest.fixture(scope="module")
def themed_site_output(tmp_path_factory: pytest.TempPathFactory) -> Path:
    repo_root = Path(__file__).resolve().parents[1]
    output_dir = tmp_path_factory.mktemp("pelican-themed-output")
    subprocess.run(
        [
            "make",
            "html",
            "USE_UV=1",
            f"OUTPUTDIR={output_dir}",
        ],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    )
    return output_dir


def test_dark_mode_assets_and_toggle_present(themed_site_output: Path) -> None:
    output_dir = themed_site_output
    assert (output_dir / "extra" / "site-brand" / "site-brand.css").is_file()
    assert (output_dir / "extra" / "site-brand" / "theme.js").is_file()
    assert (output_dir / "pygments-theme.css").is_file()

    index_html = (output_dir / "index.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(index_html, "html.parser")

    # Pre-paint theme script in head prevents FOUC
    head_scripts = [s.get_text() for s in soup.head.find_all("script")]
    assert any("site-theme" in s and "data-theme" in s for s in head_scripts)

    # Theme toggle button in navbar
    toggle = soup.select_one("button[data-theme-toggle]")
    assert toggle is not None

    # Broken solarized-light.css link replaced by pygments-theme.css
    stylesheets = [link.get("href", "") for link in soup.find_all("link", rel="stylesheet")]
    assert not any("solarized-light.css" in href for href in stylesheets)
    assert any("pygments-theme.css" in href for href in stylesheets)

    # Shared theme controller script included
    script_srcs = [s.get("src", "") for s in soup.find_all("script")]
    assert any("extra/site-brand/theme.js" in src for src in script_srcs)


def test_dual_theme_paper_figures_rendered(themed_site_output: Path) -> None:
    output_dir = themed_site_output
    assert (output_dir / "images" / "rigotti2013-dark.png").is_file()
    assert (output_dir / "images" / "Poldrack_Scanning_2017-dark.png").is_file()

    rigotti_page = (
        output_dir
        / "journal-club-estimating-the-dimensionality-of-neuronal-representations-during-cognitive-tasks.html"
    )
    assert rigotti_page.is_file()
    rigotti_soup = BeautifulSoup(rigotti_page.read_text(encoding="utf-8"), "html.parser")
    light_img = rigotti_soup.select_one("img.theme-img-light")
    dark_img = rigotti_soup.select_one("img.theme-img-dark")
    assert light_img is not None and "rigotti2013.png" in light_img.get("src", "")
    assert dark_img is not None and "rigotti2013-dark.png" in dark_img.get("src", "")

    power2_page = output_dir / "the-curse-of-low-statistical-power.html"
    assert power2_page.is_file()
    power2_soup = BeautifulSoup(power2_page.read_text(encoding="utf-8"), "html.parser")
    assert power2_soup.body.get("data-article-slug") == "the-curse-of-low-statistical-power"
    assert power2_soup.select_one("img.theme-img-light") is not None
    assert power2_soup.select_one("img.theme-img-dark") is not None


def test_mermaid_supports_dynamic_theme_switching(themed_site_output: Path) -> None:
    output_dir = themed_site_output
    page = output_dir / "from-prompts-to-loop-engineering-and-back.html"
    assert page.is_file()
    text = page.read_text(encoding="utf-8")
    assert "site-theme-change" in text
    assert "#141617" in text


def test_heatmap_notebooks_emit_dark_figure_variants(themed_site_output: Path) -> None:
    output_dir = themed_site_output
    gabor_page = output_dir / "gabor-filter-models-for-visual-neuroscience.html"
    assert gabor_page.is_file()
    soup = BeautifulSoup(gabor_page.read_text(encoding="utf-8"), "html.parser")
    dark_imgs = soup.select("img.theme-img-dark")
    light_imgs = soup.select("img.theme-img-light")
    assert len(dark_imgs) == 10
    assert len(light_imgs) == 10
    for idx in range(10):
        assert (
            output_dir
            / "images"
            / "nb-dark"
            / f"gabor-filter-models-for-visual-neuroscience-{idx}.png"
        ).is_file()

