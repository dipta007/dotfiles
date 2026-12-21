"""Shared utilities for skill-creator scripts."""

import errno
import json
import subprocess
from pathlib import Path


def generate_text(prompt: str, model: str | None, timeout: int = 300) -> str:
    """Use OpenCode's stateless text endpoint. It has no agent or tools."""
    body = {"prompt": prompt}
    if model is not None:
        provider, _, name = model.partition("/")
        name, separator, variant = name.partition("#")
        if not provider or not name or (separator and not variant):
            raise ValueError("Use an OpenCode model in provider/model or provider/model#variant format")
        body["model"] = {"providerID": provider, "id": name}
        if variant:
            body["model"]["variant"] = variant

    command = ["opencode", "api", "post", "/api/experimental/generate/text",
               "--data", json.dumps(body, ensure_ascii=False)]
    try:
        result = subprocess.run(command, stdin=subprocess.DEVNULL, capture_output=True,
                                timeout=timeout, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"OpenCode timed out after {timeout}s") from None
    except OSError as error:
        if error.errno == errno.E2BIG:
            raise RuntimeError("Prompt exceeds the command line limit. Shorten the skill or history.") from None
        raise RuntimeError(f"Cannot run OpenCode: {error.strerror}") from None

    if result.returncode:
        raise RuntimeError(f"OpenCode exited {result.returncode}. Check the service, model and provider.")
    try:
        text = json.loads(result.stdout)["data"]["text"]
    except (ValueError, KeyError, TypeError):
        raise RuntimeError("Invalid OpenCode text response") from None
    if not isinstance(text, str) or not text.strip():
        raise RuntimeError("OpenCode returned no text")
    return text.strip()


def parse_skill_md(skill_path: Path) -> tuple[str, str, str]:
    """Parse a SKILL.md file, returning (name, description, full_content)."""
    content = (skill_path / "SKILL.md").read_text()
    lines = content.split("\n")

    if lines[0].strip() != "---":
        raise ValueError("SKILL.md missing frontmatter (no opening ---)")

    end_idx = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end_idx = i
            break

    if end_idx is None:
        raise ValueError("SKILL.md missing frontmatter (no closing ---)")

    name = ""
    description = ""
    frontmatter_lines = lines[1:end_idx]
    i = 0
    while i < len(frontmatter_lines):
        line = frontmatter_lines[i]
        if line.startswith("name:"):
            name = line[len("name:"):].strip().strip('"').strip("'")
        elif line.startswith("description:"):
            value = line[len("description:"):].strip()
            # Handle YAML multiline indicators (>, |, >-, |-)
            if value in (">", "|", ">-", "|-"):
                continuation_lines: list[str] = []
                i += 1
                while i < len(frontmatter_lines) and (frontmatter_lines[i].startswith("  ") or frontmatter_lines[i].startswith("\t")):
                    continuation_lines.append(frontmatter_lines[i].strip())
                    i += 1
                description = " ".join(continuation_lines)
                continue
            else:
                description = value.strip('"').strip("'")
        i += 1

    return name, description, content
