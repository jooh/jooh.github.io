from __future__ import annotations

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

from publishconf import *  # noqa: F403, E402

THEME = "simple"
THEME_TEMPLATES_OVERRIDES = []
