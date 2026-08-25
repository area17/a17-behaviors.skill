#!/usr/bin/env python3
"""Scaffold an a17 behavior inside an existing app."""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from pathlib import Path


SKIP_DIRS = {
    ".git",
    ".next",
    ".nuxt",
    "coverage",
    "dist",
    "build",
    "node_modules",
    "vendor",
}

CANDIDATE_SUFFIXES = (
    Path("js/behaviors"),
    Path("src/js/behaviors"),
    Path("frontend/scripts/behaviors"),
    Path("resources/frontend/scripts/behaviors"),
    Path("scripts/behaviors"),
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scaffold a new @area17/a17-behaviors behavior in an existing app."
    )
    parser.add_argument("app_root", help="Path to the app or repository root")
    parser.add_argument("behavior_name", help="Behavior name and file stem, for example showAlert")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be created without modifying files",
    )
    return parser.parse_args()


def is_behavior_name_valid(name: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", name))


def iter_dirs(root: Path):
    for current_root, dirnames, _filenames in root.walk():
        dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS]
        yield current_root


def find_candidate_directories(app_root: Path) -> list[Path]:
    matches = []
    lowered_suffixes = {str(suffix).lower() for suffix in CANDIDATE_SUFFIXES}

    for current_dir in iter_dirs(app_root):
        current_str = str(current_dir.relative_to(app_root)).lower()
        if current_str in lowered_suffixes and (current_dir / "index.js").exists():
            matches.append(current_dir)
            continue

        if current_dir.name != "behaviors":
            continue

        if not (current_dir / "index.js").exists():
            continue

        parent_parts = {part.lower() for part in current_dir.parts}
        if {"js", "scripts", "frontend"} & parent_parts:
            matches.append(current_dir)

    return sorted(set(matches), key=lambda path: (len(path.parts), str(path)))


def choose_behavior_dir(candidates: list[Path]) -> Path:
    if not candidates:
        raise ValueError("No behaviors directory with an index.js file was found.")
    if len(candidates) == 1:
        return candidates[0]

    ranked = sorted(
        candidates,
        key=lambda path: (
            score_candidate(path),
            -len(path.parts),
            str(path),
        ),
        reverse=True,
    )
    top = ranked[0]
    if len(ranked) > 1 and score_candidate(ranked[0]) == score_candidate(ranked[1]):
        candidate_list = "\n".join(f"- {path}" for path in ranked)
        raise ValueError(
            "Multiple plausible behaviors directories were found.\n"
            f"{candidate_list}\n"
            "Choose one explicitly by rerunning the script from the intended app root."
        )
    return top


def score_candidate(path: Path) -> int:
    score = 0
    path_string = str(path).lower()
    for idx, suffix in enumerate(CANDIDATE_SUFFIXES):
        if path_string.endswith(str(suffix).lower()):
            score += 100 - idx
    if "resources" in path.parts:
        score += 3
    if "frontend" in path.parts:
        score += 2
    return score


def detect_existing_behavior_files(behavior_dir: Path) -> list[Path]:
    return sorted(
        [
            path
            for path in behavior_dir.glob("*.js")
            if path.name != "index.js" and path.is_file()
        ]
    )


def detect_semicolon(index_text: str, sample_texts: list[str]) -> str:
    export_lines = [
        line
        for line in index_text.splitlines()
        if extract_export_identifier(line) is not None
    ]
    if export_lines:
        semicolons = sum(1 for line in export_lines if line.rstrip().endswith(";"))
        return ";" if semicolons * 2 >= len(export_lines) else ""

    joined = "\n".join([index_text, *sample_texts])
    return ";" if joined.count(";") >= max(2, joined.count(";\n")) else ""


def detect_style(index_path: Path, sample_paths: list[Path]) -> dict[str, object]:
    index_text = index_path.read_text()
    sample_texts = [path.read_text() for path in sample_paths[:2]]
    texts = [index_text, *sample_texts]
    joined = "\n".join(texts)

    quote_counts = Counter({"'": joined.count("'"), '"': joined.count('"')})
    quote = "'" if quote_counts["'"] >= quote_counts['"'] else '"'

    semicolon = detect_semicolon(index_text, sample_texts)
    extension = ".js" if re.search(r"from ['\"][.]/[^'\"]+\.js['\"]", index_text) else ""

    indentation = "  "
    for line in texts[1].splitlines() if len(texts) > 1 else []:
        if line.startswith("    "):
            indentation = "    "
            break

    export_name = detect_export_name(index_text)

    return {
        "quote": quote,
        "semicolon": semicolon,
        "extension": extension,
        "indentation": indentation,
        "export_name": export_name,
    }


def detect_export_name(index_text: str) -> str | None:
    matches = [
        identifier
        for line in index_text.splitlines()
        if (identifier := extract_export_identifier(line)) is not None
    ]
    if not matches:
        return None

    camel = sum(1 for name in matches if name[:1].islower())
    pascal = sum(1 for name in matches if name[:1].isupper())
    if camel >= pascal:
        return "camel"
    return "pascal"


def derive_export_identifier(behavior_name: str, export_style: str | None) -> str:
    if export_style == "pascal":
        return behavior_name[0].upper() + behavior_name[1:]
    return behavior_name[0].lower() + behavior_name[1:]


def build_behavior_template(behavior_name: str, export_identifier: str, style: dict[str, object]) -> str:
    quote = style["quote"]
    semicolon = style["semicolon"]
    indent = style["indentation"]

    lines = [
        f"import {{ createBehavior }} from {quote}@area17/a17-behaviors{quote}{semicolon}",
        "",
        f"const {export_identifier} = createBehavior(",
        f"{indent}{quote}{behavior_name}{quote},",
        f"{indent}{{}},",
        f"{indent}{{",
        f"{indent * 2}init() {{}},",
        f"{indent}}}",
        f"){semicolon}",
        "",
        f"export default {export_identifier}{semicolon}",
        "",
    ]
    return "\n".join(lines)


def build_export_line(export_identifier: str, behavior_name: str, style: dict[str, object]) -> str:
    quote = style["quote"]
    semicolon = style["semicolon"]
    extension = style["extension"]
    return (
        f"export {{ default as {export_identifier} }} from "
        f"{quote}./{behavior_name}{extension}{quote}{semicolon}"
    )


def extract_export_identifier(export_line: str) -> str | None:
    if export_line.lstrip().startswith("//"):
        return None
    match = re.match(
        r"\s*export\s+\{\s+default\s+as\s+([A-Za-z0-9_]+)\s+\}",
        export_line,
    )
    if not match:
        return None
    return match.group(1)


def is_alphabetized_export_block(lines: list[str]) -> bool:
    export_identifiers = [
        identifier
        for line in lines
        if (identifier := extract_export_identifier(line)) is not None
    ]
    if len(export_identifiers) < 2:
        return False

    normalized = [identifier.casefold() for identifier in export_identifiers]
    return normalized == sorted(normalized)


def append_export(index_path: Path, export_line: str) -> None:
    current = index_path.read_text()
    stripped = current.rstrip("\n")
    lines = stripped.splitlines()

    if export_line in lines:
        raise ValueError(f"{index_path} already exports this behavior.")

    if is_alphabetized_export_block(lines):
        new_identifier = extract_export_identifier(export_line)
        insert_at = len(lines)

        for idx, line in enumerate(lines):
            existing_identifier = extract_export_identifier(line)
            if existing_identifier is None:
                continue
            if existing_identifier.casefold() > new_identifier.casefold():
                insert_at = idx
                break

        lines.insert(insert_at, export_line)
    else:
        lines.append(export_line)

    index_path.write_text("\n".join(lines) + "\n")


def main() -> int:
    args = parse_args()
    app_root = Path(args.app_root).expanduser().resolve()
    behavior_name = args.behavior_name

    if not app_root.exists() or not app_root.is_dir():
        print(f"[ERROR] App root does not exist or is not a directory: {app_root}", file=sys.stderr)
        return 1

    if not is_behavior_name_valid(behavior_name):
        print(
            "[ERROR] Behavior name must be an alphanumeric JavaScript identifier in camelCase or PascalCase.",
            file=sys.stderr,
        )
        return 1

    try:
        behavior_dir = choose_behavior_dir(find_candidate_directories(app_root))
    except ValueError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    index_path = behavior_dir / "index.js"
    behavior_path = behavior_dir / f"{behavior_name}.js"

    if behavior_path.exists():
        print(f"[ERROR] Behavior file already exists: {behavior_path}", file=sys.stderr)
        return 1

    style = detect_style(index_path, detect_existing_behavior_files(behavior_dir))
    export_identifier = derive_export_identifier(behavior_name, style["export_name"])
    behavior_template = build_behavior_template(behavior_name, export_identifier, style)
    export_line = build_export_line(export_identifier, behavior_name, style)

    if args.dry_run:
        print(f"Behavior directory: {behavior_dir}")
        print(f"Behavior file: {behavior_path}")
        print(f"Index file: {index_path}")
        print("")
        print("--- New behavior file ---")
        print(behavior_template, end="")
        print("--- Index export ---")
        print(export_line)
        return 0

    behavior_path.write_text(behavior_template)
    append_export(index_path, export_line)

    print(f"[OK] Created {behavior_path}")
    print(f"[OK] Updated {index_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
