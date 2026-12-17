"""Create a portable skill archive and a single Markdown guide, offline."""

import argparse
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "ai-coding-governance"
RESOURCE = re.compile(r"\[([^\]]+)\]\((references/[^)]+\.md)\)")
FILES = ("SKILL.md", "LICENSE", "agents/openai.yaml", "references/placement.md",
         "references/verification.md", "scripts/inventory.py")


def render_guide():
    _, _, body = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---\n", 2)
    sections = []

    def inline(match):
        label, relative = match.groups()
        if relative not in FILES:
            raise ValueError(f"Unpackaged reference: {relative}")
        content = (SKILL / relative).read_text(encoding="utf-8").strip()
        sections.append(content)
        return f"{label} (included below)"

    body = "\n\n".join(p for p in body.split("\n\n") if "](scripts/" not in p)
    body = RESOURCE.sub(inline, body)
    notice = (SKILL / "LICENSE").read_text(encoding="utf-8").strip()
    return "\n\n".join([body.strip(), *sections, "# License", notice]) + "\n"


def package(output):
    files = [SKILL / name for name in FILES]
    for item in files:
        if not item.is_file() or item.resolve() != item:
            raise ValueError(f"Missing or linked package file: {item.name}")
    guide = render_guide()
    output.mkdir(parents=True, exist_ok=True)
    with ZipFile(output / (SKILL.name + ".zip"), "w") as archive:
        for item in files:
            entry = ZipInfo(item.relative_to(SKILL.parent).as_posix())
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, item.read_bytes(), compress_type=ZIP_DEFLATED)
    (output / (SKILL.name + ".md")).write_bytes(guide.encode("utf-8"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    package(parser.parse_args().output)
