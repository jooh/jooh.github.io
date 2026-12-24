# Repository guide

## Overview
- This repo is a Pelican static site. Source content lives in `content/` with themes in
  `pelican-themes/` and plugins in `pelican-plugins/`.
- Configuration is split between `pelicanconf.py` (local/dev defaults) and
  `publishconf.py` (production settings like `SITEURL` and feeds).
- The generated site is written to the `output/` directory.

## Makefile workflow (main entry point)
- `make html` builds the site from `content/` into `output/` using `pelicanconf.py`.
- `make publish` builds with `publishconf.py` for production output.
- `make serve`, `make devserver`, and `make regenerate` run local rebuild/serve loops.
- **Deployment**: Do **not** run `make github` locally. Pushing to the `source` branch
  automatically triggers `.github/workflows/cd.yml`, which runs `make USE_UV=1 github`
  (building with `publishconf.py` and pushing `output/` to `main` via `ghp-import` for
  GitHub Pages).

## Environment notes
- The repo expects Python tooling and Pelican. If using `uv`, set `USE_UV=1` when
  invoking Makefile targets so commands run via `uv run`.
- Testing is run with `uv run pytest` (or `make test` with `USE_UV=1`).
