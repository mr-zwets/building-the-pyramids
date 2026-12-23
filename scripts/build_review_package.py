"""Bundle the engine review for someone without access to this repository. Writes to build/review/ (not committed).

- engine-review.zip: the question sheet, the prompt and everything needed to run the engine.
- engine-code.txt: engine source, constants and the three passing plans in one file, for a chat model.
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "review"
FOLDERS = ("src", "tests", "scripts", "evidence", "docs", "plans", "reports", "worldviews")
FILES = ("README.md", "AGENTS.md", "CLAUDE.md", "pyproject.toml", "uv.lock")
PASSING = ("mode-a-engineer", "strict-w1a-traditionalist", "w6-wildcard-resonant-swings")
PRIVATE = re.compile(rb"/home/\w+|/Users/\w+|[\w.+-]+@(?:hotmail|gmail|outlook)\.\w+")


def _package_files() -> list[Path]:
    found = [ROOT / f for f in FILES if (ROOT / f).exists()]
    for folder in FOLDERS:
        found += [p for p in (ROOT / folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    return sorted(found)


def _code_files() -> list[Path]:
    src = ROOT / "src" / "pyramids"
    code = [p for d in ("bounds", "engine1", "engine2") for p in sorted((src / d).glob("*.py"))]
    data = [ROOT / "evidence" / f for f in ("primitives.yaml", "engine-constants.yaml")]
    data.append(ROOT / "evidence" / "sites" / "giza-khufu" / "site.yaml")
    plans = [ROOT / "plans" / "agent-runs" / f"2026-12-22-{n}" / "plan.yaml" for n in PASSING]
    plans += [
        ROOT / "plans" / "agent-runs" / f"2026-12-23-{n}-staged" / "plan.yaml"
        for n in ("engineer", "traditionalist")
    ]
    return [src / "core" / "schemas.py", *code, *data, *plans]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files = _package_files()
    private = [str(p.relative_to(ROOT)) for p in files if PRIVATE.search(p.read_bytes())]
    if private:
        raise SystemExit(f"Personal paths or addresses found, nothing written: {private}")
    with zipfile.ZipFile(OUT / "engine-review.zip", "w", zipfile.ZIP_DEFLATED) as bundle:
        for p in files:
            bundle.write(p, Path("building-the-pyramids") / p.relative_to(ROOT))
    text = "\n".join(f"===== {p.relative_to(ROOT)} =====\n{p.read_text()}" for p in _code_files())
    (OUT / "engine-code.txt").write_text(text)
    for name in ("engine-review-package.md", "engine-review-prompt.md"):
        (OUT / name).write_text((ROOT / "docs" / name).read_text())
    for p in sorted(OUT.iterdir()):
        print(f"{p}  {p.stat().st_size / 1024:,.0f} kB")


if __name__ == "__main__":
    main()
