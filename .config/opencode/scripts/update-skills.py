"""Update verified OpenCode skill copies. Use --check for a read-only preview."""
import argparse
import ast
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile
from datetime import datetime, timezone


ROOT = Path.home() / ".config/opencode/skills"
STATE = Path.home() / ".local/state/opencode/skill-updates"
SOURCES = Path(__file__).with_name("skill-sources.json")
MAX_SIZE = 16 * 1024 * 1024


def snapshot(root):
    if root.is_symlink() or not root.is_dir() or root.resolve() != root.absolute():
        raise ValueError("missing or linked directory")
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError("unexpected file type")
        if path.is_file():
            if path.stat().st_size > MAX_SIZE:
                raise ValueError("oversized file")
            files[str(path.relative_to(root))] = (path.stat().st_mode & 0o777, path.read_bytes())
    return files


def digest(files):
    return hashlib.sha256(json.dumps([
        (path, mode, hashlib.sha256(data).hexdigest())
        for path, (mode, data) in sorted(files.items())
    ]).encode()).hexdigest()


def compatible(old, new):
    if "SKILL.md" not in new or old.keys() - new.keys():
        return False
    for name, (mode, data) in new.items():
        if old.get(name) == (mode, data):
            continue
        path = Path(name)
        if path.is_absolute() or any(p.startswith(".") for p in path.parts) or "\\" in name:
            return False
        if name != "SKILL.md" and path.name.lower() == "skill.md":
            return False
        if name not in old and (path.suffix != ".md" or mode != 0o644):
            return False
        if name in old and old[name][0] != mode:
            return False
        text = data.decode()
        if "\0" in text or re.search(r"\.claude/|\.agents/|mcp__|CLAUDE_PLUGIN_ROOT|claude -p|AskUserQuestion", text):
            return False
        if path.suffix == ".py":
            ast.parse(text)
            metadata = r"(?ms)^# /// script$.*?^# ///$"
            if re.findall(metadata, text) != re.findall(metadata, old[name][1].decode()):
                return False
        elif path.suffix == ".sh":
            subprocess.run(["/bin/bash", "--noprofile", "--norc", "-n"], input=data, check=True,
                           stderr=subprocess.PIPE, env={"PATH": "/usr/bin:/bin"}, timeout=10)
        elif path.suffix != ".md":
            return False
        if name == "SKILL.md":
            def header(value):
                parts = value.decode().split("\n---\n", 1)
                if len(parts) != 2 or not parts[0].startswith("---\n") or not parts[1].strip():
                    raise ValueError("invalid skill header")
                return parts[0]
            before, after = header(old[name][1]), header(data)
            if before != after:
                return False
    return True


def apply(skill, new, baseline, backup, check=False):
    old = snapshot(skill)
    if new == old:
        return "current"
    if not baseline or digest(old) != baseline:
        return "review: custom or locally changed"
    try:
        if not compatible(old, new):
            return "review: file, metadata or compatibility change"
    except (ValueError, SyntaxError, subprocess.SubprocessError):
        return "review: validation failed"
    if check:
        return "available"
    backup.parent.mkdir(parents=True, exist_ok=True)
    if backup.exists() or backup.is_symlink():
        raise ValueError("backup already exists")
    with tempfile.TemporaryDirectory(dir=skill.parent, prefix=".update-") as tmp:
        stage = Path(tmp) / "candidate"
        for name, (mode, data) in new.items():
            target = stage / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            target.chmod(mode)
        if snapshot(stage) != new or snapshot(skill) != old:
            return "review: concurrent changes"
        skill.rename(backup)
        try:
            stage.rename(skill)
        except BaseException:
            backup.rename(skill)
            raise
    return "updated"


def git(repo, *args):
    env = {"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
           "GIT_TERMINAL_PROMPT": "0", "LC_ALL": "C"}
    return subprocess.run(["/usr/bin/git", "-c", "core.hooksPath=/dev/null", *args], env=env,
                          cwd=repo, check=True, capture_output=True, timeout=90).stdout


def upstream(repo, revision, folder):
    path = f"{folder}/SKILL.md" if folder else "SKILL.md"
    if not git(repo, "ls-tree", revision, "--", path).startswith(b"100"):
        return None
    tree = f"{revision}:{folder}" if folder else revision
    listing = git(repo, "ls-tree", "-rlz", tree).split(b"\0")
    if any(not line.startswith((b"100644 blob ", b"100755 blob ")) for line in listing if line):
        raise ValueError("unsafe tree entry")
    if sum(int(line.split(None, 4)[3]) for line in listing if line) > MAX_SIZE:
        raise ValueError("oversized skill")
    raw = git(repo, "archive", "--format=tar", tree)
    if len(raw) > MAX_SIZE:
        raise ValueError("oversized skill")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for item in archive:
            if item.isdir():
                continue
            if not item.isfile() or item.name in files:
                raise ValueError("link or duplicate in upstream")
            files[item.name] = (0o755 if item.mode & 0o111 else 0o644, archive.extractfile(item).read())
    return files


def source_tree(repo, revision, folder):
    path = f"{folder}/SKILL.md" if folder else "SKILL.md"
    if not git(repo, "ls-tree", revision, "--", path).startswith(b"100"):
        return None
    tree = f"{revision}:{folder}" if folder else f"{revision}^{{tree}}"
    return git(repo, "rev-parse", "--verify", tree).decode().strip()


def save(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    tmp.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    lock = (STATE / "lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    versions = STATE / "installed.json"
    installed = json.loads(versions.read_text()) if versions.exists() else {}
    tracked = STATE / "custom-trees.json"
    custom = json.loads(tracked.read_text()) if tracked.exists() else {}
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    results = {}
    revisions = {}
    for provider, entries in json.loads(SOURCES.read_text()).items():
        repo = STATE / "repos" / provider
        try:
            if not re.fullmatch(r"[\w-]+/[\w.-]+", provider) or ".." in provider:
                raise ValueError("invalid repository")
            repo.mkdir(parents=True, exist_ok=True)
            if not (repo / "HEAD").exists():
                git(repo, "init", "--bare", "--quiet")
            git(repo, "fetch", "--quiet", "--depth=1", "--no-tags", "--no-auto-maintenance",
                f"https://github.com/{provider}.git", "HEAD")
            revision = git(repo, "rev-parse", "FETCH_HEAD").decode().strip()
            revisions[provider] = revision
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            for name in entries:
                results[name] = f"error: fetch {provider} ({type(error).__name__})"
            continue
        for name, (folder, original) in entries.items():
            try:
                if not re.fullmatch(r"[\w-]+(?:/[\w-]+)*", name):
                    raise ValueError("invalid path")
                if not original:
                    tree = source_tree(repo, revision, folder)
                    if not tree:
                        results[name] = "review: upstream missing or renamed"
                    elif custom.setdefault(name, tree) != tree:
                        results[name] = "review: upstream changed for custom port"
                    else:
                        results[name] = "protected"
                    continue
                new = upstream(repo, revision, folder)
                if new is None:
                    results[name] = "review: upstream missing or renamed"
                    continue
                result = apply(ROOT / name, new, installed.get(name, original),
                               STATE / "backups" / stamp / name, args.check)
                if result == "updated":
                    installed[name] = digest(new)
                    save(versions, installed)
                results[name] = result
            except (ValueError, OSError, subprocess.SubprocessError, tarfile.TarError) as error:
                results[name] = f"error: {type(error).__name__}"
    report = STATE / ("preview.json" if args.check else "latest.json")
    if not args.check:
        save(tracked, custom)
    save(report, {"time": stamp, "revisions": revisions, "skills": results})
    for status in ("current", "protected", "available", "updated", "review", "error"):
        names = [name for name, result in results.items() if result.startswith(status)]
        if names:
            print(f"{status}: {len(names)}", "" if status in ("current", "protected") else ", ".join(names))
    print("Details:", report)
    if any(s.startswith("error") for s in results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
