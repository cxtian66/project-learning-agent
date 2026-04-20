from __future__ import annotations

from pathlib import Path


MAX_FILES = 40
MAX_FILE_CHARS = 12000
MAX_TOTAL_CHARS = 50000
TEXT_FILE_EXTENSIONS = {
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".mjs",
    ".cjs",
    ".json",
    ".md",
    ".mdx",
    ".yml",
    ".yaml",
    ".css",
    ".scss",
    ".html",
    ".py",
    ".go",
    ".rs",
    ".java",
    ".kt",
    ".sh",
}

IGNORED_NAMES = {
    ".git",
    ".next",
    "node_modules",
    "dist",
    "build",
    "coverage",
    ".qoder",
    "__pycache__",
    ".venv",
    "venv",
}


def collect_project_context(project_path: Path) -> dict:
    ensure_directory(project_path)

    rules = read_rules(project_path)
    file_paths = walk_project(project_path)
    prioritized = prioritize_project_files(file_paths, project_path)[:MAX_FILES]
    files = read_files_within_budget(prioritized, project_path)

    return {
        "mode": "project",
        "project_path": str(project_path),
        "rules": rules,
        "file_tree": render_file_tree(prioritized, project_path),
        "files": files,
    }


def collect_file_context(file_path: Path) -> dict:
    if not file_path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    project_path = file_path.parent
    rules = read_rules(project_path)
    content = file_path.read_text(encoding="utf-8")

    return {
        "mode": "file",
        "project_path": str(project_path),
        "rules": rules,
        "target_file": str(file_path),
        "files": [
            {
                "path": str(file_path),
                "content": truncate(content, MAX_FILE_CHARS),
            }
        ],
    }


def collect_feature_context(project_path: Path, keyword: str) -> dict:
    ensure_directory(project_path)

    rules = read_rules(project_path)
    file_paths = walk_project(project_path)
    matched = filter_feature_files(file_paths, keyword, project_path)[:MAX_FILES]
    fallback = matched if matched else prioritize_project_files(file_paths, project_path)[:15]
    files = read_files_within_budget(fallback, project_path)

    return {
        "mode": "feature",
        "keyword": keyword,
        "project_path": str(project_path),
        "rules": rules,
        "file_tree": render_file_tree(fallback, project_path),
        "files": files,
    }


def build_project_prompt(context: dict) -> str:
    return "\n".join(
        [
            "You are analyzing a software project.",
            "",
            "Follow these rules exactly:",
            context["rules"],
            "",
            f"Project path: {context['project_path']}",
            "",
            "Candidate file tree:",
            context["file_tree"],
            "",
            "File excerpts:",
            render_files(context["files"]),
            "",
            "Task:",
            "Explain this project using the required format from the rules. Base every claim on the provided files. If information is missing, say which files should be checked next.",
        ]
    )


def build_file_prompt(context: dict) -> str:
    return "\n".join(
        [
            "You are explaining a single file inside a software project.",
            "",
            "Follow these rules exactly:",
            context["rules"],
            "",
            f"Target file: {context['target_file']}",
            "",
            "File content:",
            render_files(context["files"]),
            "",
            "Task:",
            "Explain this file using the file-explanation structure from the rules. Focus on role, dependencies, and system position. Avoid line-by-line commentary.",
        ]
    )


def build_feature_prompt(context: dict) -> str:
    return "\n".join(
        [
            "You are mapping a feature inside a software project.",
            "",
            "Follow these rules exactly:",
            context["rules"],
            "",
            f"Project path: {context['project_path']}",
            f"Feature keyword: {context['keyword']}",
            "",
            "Potentially relevant file tree:",
            context["file_tree"],
            "",
            "Relevant file excerpts:",
            render_files(context["files"]),
            "",
            "Task:",
            "Map this feature using the required feature-analysis structure from the rules. Build a real file-level call chain when supported by the evidence. Clearly mark any gaps.",
        ]
    )


def read_rules(project_path: Path) -> str:
    local_path = project_path / "AGENTS.md"
    fallback_path = Path.cwd() / "AGENTS.md"

    if local_path.is_file():
        return local_path.read_text(encoding="utf-8")

    if fallback_path.is_file():
        return fallback_path.read_text(encoding="utf-8")

    raise FileNotFoundError("AGENTS.md not found in the target path or current working directory.")


def ensure_directory(project_path: Path) -> None:
    if not project_path.is_dir():
        raise FileNotFoundError(f"Directory not found: {project_path}")


def walk_project(root_path: Path) -> list[Path]:
    results: list[Path] = []

    for path in root_path.rglob("*"):
        if should_ignore(path):
            continue
        if path.is_file() and is_text_file(path):
            results.append(path)

    return results


def should_ignore(path: Path) -> bool:
    return any(part in IGNORED_NAMES for part in path.parts)


def is_text_file(file_path: Path) -> bool:
    return file_path.suffix.lower() in TEXT_FILE_EXTENSIONS or file_path.name == "package.json"


def prioritize_project_files(file_paths: list[Path], project_path: Path) -> list[Path]:
    return sorted(file_paths, key=lambda item: score_project_file(item, project_path), reverse=True)


def score_project_file(file_path: Path, project_path: Path) -> int:
    relative = normalize(file_path.relative_to(project_path))
    score = 0

    if relative == "package.json":
        score += 120
    if relative.endswith("app/page.tsx"):
        score += 110
    if relative.endswith("app/layout.tsx"):
        score += 110
    if relative.endswith("pages/index.tsx"):
        score += 110
    if "/app/api/" in f"/{relative}":
        score += 100
    if "/pages/api/" in f"/{relative}":
        score += 100
    if relative.startswith("app/"):
        score += 80
    if relative.startswith("pages/"):
        score += 80
    if relative.startswith("components/"):
        score += 70
    if relative.startswith("services/") or relative.startswith("lib/"):
        score += 70
    if relative.startswith("store/") or "context" in relative:
        score += 60
    if relative.endswith("README.md"):
        score += 50
    if relative.endswith(".md"):
        score += 10

    return score


def filter_feature_files(file_paths: list[Path], keyword: str, project_path: Path) -> list[Path]:
    term = keyword.lower()

    matched = []
    for file_path in file_paths:
        relative = normalize(file_path.relative_to(project_path))
        if term in relative.lower():
            matched.append((len(relative), file_path))

    matched.sort(key=lambda item: item[0])
    return [file_path for _, file_path in matched]


def read_files_within_budget(file_paths: list[Path], project_path: Path) -> list[dict]:
    files: list[dict] = []
    total = 0

    for file_path in file_paths:
        if total >= MAX_TOTAL_CHARS:
            break

        try:
            content = file_path.read_text(encoding="utf-8")
        except OSError:
            continue

        remaining = min(MAX_FILE_CHARS, MAX_TOTAL_CHARS - total)
        truncated = truncate(content, remaining)
        total += len(truncated)
        files.append(
            {
                "path": normalize(file_path.relative_to(project_path)),
                "content": truncated,
            }
        )

    return files


def render_file_tree(file_paths: list[Path], project_path: Path) -> str:
    if not file_paths:
        return "(no matching files found)"

    return "\n".join(f"- {normalize(file_path.relative_to(project_path))}" for file_path in file_paths)


def render_files(files: list[dict]) -> str:
    if not files:
        return "(no file excerpts collected)"

    return "\n\n".join(
        f"## {normalize(Path(file['path']))}\n```\n{file['content']}\n```" for file in files
    )


def truncate(value: str, max_chars: int) -> str:
    if len(value) <= max_chars:
        return value

    return f"{value[: max(0, max_chars - 32)]}\n\n[truncated for context budget]\n"


def normalize(value: Path | str) -> str:
    return str(value).replace("\\", "/")
