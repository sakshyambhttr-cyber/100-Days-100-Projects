"""Minimal CLI argument parser for flags, `--key=value`, and positionals."""

from __future__ import annotations


def parse_cli(argv: list[str]) -> tuple[dict[str, str | bool], list[str]]:
    options: dict[str, str | bool] = {}
    positionals: list[str] = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--":
            positionals.extend(argv[i + 1 :])
            break
        if arg.startswith("--"):
            body = arg[2:]
            if "=" in body:
                k, v = body.split("=", 1)
                options[k] = v
            elif i + 1 < len(argv) and not argv[i + 1].startswith("-"):
                options[body] = argv[i + 1]
                i += 1
            else:
                options[body] = True
        else:
            positionals.append(arg)
        i += 1
    return options, positionals
