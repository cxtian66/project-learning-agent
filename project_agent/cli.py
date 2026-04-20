from __future__ import annotations

import argparse
from pathlib import Path

from project_agent.context import (
    build_feature_prompt,
    build_file_prompt,
    build_project_prompt,
    collect_feature_context,
    collect_file_context,
    collect_project_context,
)
from project_agent.llm import call_model


HELP_TEXT = """project-agent

Usage:
  project-agent explain-project <path> [--print-prompt]
  project-agent explain-file <file> [--print-prompt]
  project-agent map-feature <keyword> <path> [--print-prompt]
  project-agent --help

Environment:
  PROJECT_AGENT_API_KEY     Required for model calls
  PROJECT_AGENT_MODEL       Optional, default: gpt-4.1-mini
  PROJECT_AGENT_BASE_URL    Optional, default: https://api.openai.com/v1

Examples:
  project-agent explain-project .
  project-agent explain-file app/api/chat/route.ts
  project-agent map-feature login .
  project-agent explain-project . --print-prompt
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="project-agent",
        description="Analyze software projects using the rules from AGENTS.md.",
        epilog=HELP_TEXT,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest="command")

    explain_project = subparsers.add_parser("explain-project")
    explain_project.add_argument("path", nargs="?", default=".")
    explain_project.add_argument("--print-prompt", action="store_true")

    explain_file = subparsers.add_parser("explain-file")
    explain_file.add_argument("file")
    explain_file.add_argument("--print-prompt", action="store_true")

    map_feature = subparsers.add_parser("map-feature")
    map_feature.add_argument("keyword")
    map_feature.add_argument("path", nargs="?", default=".")
    map_feature.add_argument("--print-prompt", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.command:
        parser.print_help()
        return

    if args.command == "explain-project":
        project_path = Path(args.path).resolve()
        context = collect_project_context(project_path)
        prompt = build_project_prompt(context)
        output_result(prompt, args.print_prompt)
        return

    if args.command == "explain-file":
        file_path = Path(args.file).resolve()
        context = collect_file_context(file_path)
        prompt = build_file_prompt(context)
        output_result(prompt, args.print_prompt)
        return

    if args.command == "map-feature":
        project_path = Path(args.path).resolve()
        context = collect_feature_context(project_path, args.keyword)
        prompt = build_feature_prompt(context)
        output_result(prompt, args.print_prompt)
        return

    parser.error(f"Unknown command: {args.command}")


def output_result(prompt: str, print_prompt: bool) -> None:
    if print_prompt:
        print(prompt)
        return

    result = call_model(prompt)
    print(result)
