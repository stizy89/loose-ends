"""Read-only audit of wiki links in a Markdown directory."""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys


def links(text):
    fence = None
    for line_no, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence + r"\s*", line):
                fence = None
            continue
        opening = re.match(r" {0,3}(`{3,}|~{3,})", line)
        if opening:
            marker = opening[1]
            fence = marker[0] + "{%d,}" % len(marker)
            continue
        for match in re.finditer(r"(?<!\\)\[\[([^\[\]]+)\]\]", line):
            name = match[1].split("|")[0].split("#")[0].strip()
            if name:
                yield line_no, match.start()+1, name.removesuffix(".md").strip("/")


def audit(root):
    if not root.is_dir():
        raise ValueError("Expected a vault directory")
    paths = sorted(p for p in root.rglob("*")
                   if p.suffix.lower() == ".md" and not p.is_symlink()
                   and p.is_file() and not any(part.startswith(".")
                   for part in p.relative_to(root).parts))
    index = defaultdict(list)
    notes = [p.relative_to(root).as_posix() for p in paths]
    for note in notes:
        parts = note[:-3].split("/")
        for i in range(len(parts)):
            index["/".join(parts[i:]).casefold()].append(note)
    incoming = set()
    problems = []
    for path, note in zip(paths, notes):
        for line, col, name in links(path.read_text(encoding="utf-8")):
            choices = index[name.casefold()]
            location = f"{note}:{line}:{col}"
            if not choices:
                problems.append(f"broken     {location}  [[{name}]]")
            elif len(choices) > 1:
                problems.append(f"ambiguous  {location}  {', '.join(choices)}")
            elif choices[0] != note:
                incoming.add(choices[0])
    problems.extend(f"orphan     {n}:1:1" for n in notes if n not in incoming)
    return [f"{len(notes)} notes / {len(problems)} findings", *problems]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("vault", type=Path)
    try:
        report = audit(parser.parse_args().vault)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    for row in report:
        print("".join(c if c.isprintable() else ascii(c)[1:-1] for c in row))
    sys.exit(int(len(report) > 1))
