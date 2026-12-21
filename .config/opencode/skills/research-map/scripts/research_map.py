# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Research map: a DAG of research questions (nodes) and decisions (edges).

The map lives in <repo>/research-map/map.json and is committed with the repo.
Every write records the current git HEAD so each node can be traced to code.
"""

import argparse
import fcntl
import json
import os
import re
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

MAP_DIR = "research-map"
STATUSES = ("open", "active", "answered", "dead-end")
RESOLVED = ("answered", "dead-end")


def git(*args, check=True):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f"error: git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout.strip()


def repo_root():
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("error: not inside a git repository")
    return r.stdout.strip()


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def head_stamp():
    commit = git("rev-parse", "--verify", "HEAD", check=False) or None
    # The map's own edits must not make the tree look dirty.
    dirty = bool(git("status", "--porcelain", "--", ".", f":(exclude){MAP_DIR}", check=False))
    return {"commit": commit, "dirty": dirty, "at": now()}


def web_url(remote):
    """Turn a git remote into a browsable https URL. Drops any credentials."""
    if not remote:
        return None
    m = re.match(r"^[\w.-]+@([\w.-]+):(.+?)(?:\.git)?/?$", remote)
    if m:
        return f"https://{m.group(1)}/{m.group(2)}"
    m = re.match(r"^(?:https?|ssh|git)://(?:[^@/]+@)?([\w.-]+)(?::\d+)?/(.+?)(?:\.git)?/?$", remote)
    if m:
        return f"https://{m.group(1)}/{m.group(2)}"
    return None


def slugify(name):
    return re.sub(r"[^A-Za-z0-9_.-]+", "-", name).strip("-.")[:100] or "project"


def map_path(root):
    return os.path.join(root, MAP_DIR, "map.json")


@contextmanager
def locked(root):
    git_dir = git("rev-parse", "--absolute-git-dir")
    with open(os.path.join(git_dir, "research-map.lock"), "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def load(root):
    path = map_path(root)
    if not os.path.exists(path):
        sys.exit(f"error: no map at {path}. Run `init` first.")
    with open(path) as f:
        return json.load(f)


def save(root, m):
    m["updated"] = now()
    m["repo_url"] = web_url(git("remote", "get-url", "origin", check=False)) or m.get("repo_url")
    path = map_path(root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        json.dump(m, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def get_node(m, qid):
    for n in m["nodes"]:
        if n["id"] == qid:
            return n
    sys.exit(f"error: no node {qid}. Known: {', '.join(n['id'] for n in m['nodes'])}")


def next_id(m):
    return f"Q{max((int(n['id'][1:]) for n in m['nodes']), default=0) + 1}"


def new_node(qid, question, status):
    return {"id": qid, "question": question, "status": status, "finding": None,
            "opened": head_stamp(), "resolved": None, "docs": []}


def short(stamp):
    if not stamp or not stamp.get("commit"):
        return "no-commit"
    return stamp["commit"][:7] + ("+dirty" if stamp.get("dirty") else "")


def cmd_init(a):
    root = repo_root()
    with locked(root):
        if os.path.exists(map_path(root)):
            sys.exit(f"error: map already exists at {map_path(root)}")
        m = {"schema": 1, "project": slugify(a.project or os.path.basename(root)),
             "title": a.title or a.question, "viewer_url": a.viewer_url,
             "nodes": [new_node("Q1", a.question, "active")], "edges": []}
        save(root, m)
    print(f"created {map_path(root)} (project: {m['project']}, root: Q1)")


def cmd_ask(a):
    root = repo_root()
    with locked(root):
        m = load(root)
        for p in a.parents:
            get_node(m, p)
        qid = next_id(m)
        node = new_node(qid, a.question, a.status)
        m["nodes"].append(node)
        for p in a.parents:
            m["edges"].append({"from": p, "to": qid, "decision": a.decision,
                               "commit": node["opened"]["commit"], "at": node["opened"]["at"]})
        save(root, m)
    print(f"added {qid} [{a.status}] from {', '.join(a.parents)} at {short(node['opened'])}")


def cmd_status(a):
    root = repo_root()
    with locked(root):
        m = load(root)
        n = get_node(m, a.id)
        if a.status in RESOLVED:
            if not (a.finding or n.get("finding")):
                sys.exit(f"error: {a.status} needs --finding (one line: what the result showed)")
            n["resolved"] = head_stamp()
        else:
            n["resolved"] = None
        n["status"] = a.status
        if a.finding:
            n["finding"] = a.finding
        save(root, m)
    print(f"{a.id} -> {a.status}" + (f" at {short(n['resolved'])}" if n["resolved"] else ""))


def cmd_link(a):
    root = repo_root()
    with locked(root):
        m = load(root)
        n = get_node(m, a.id)
        if re.match(r"^[a-z][a-z0-9+.-]*://", a.ref):
            doc = {"title": a.title or a.ref, "ref": a.ref, "commit": None}
        else:
            full = os.path.abspath(a.ref)
            if not os.path.exists(full):
                sys.exit(f"error: {a.ref} does not exist")
            rel = os.path.relpath(full, root)
            if rel.startswith(".."):
                sys.exit(f"error: {a.ref} is outside the repo; link a URL instead")
            doc = {"title": a.title or os.path.basename(rel), "ref": rel,
                   "commit": git("rev-parse", "--verify", "HEAD", check=False) or None}
        n["docs"] = [d for d in n["docs"] if d["ref"] != doc["ref"]] + [doc]
        save(root, m)
    print(f"linked {doc['ref']} to {a.id}")
    if doc["commit"] and git("status", "--porcelain", "--", doc["ref"], check=False):
        print(f"note: {doc['ref']} has uncommitted changes; its link shows the last committed version")


def cmd_show(a):
    root = repo_root()
    m = load(root)
    parents = {}
    for e in m["edges"]:
        parents.setdefault(e["to"], []).append(e)
    counts = {s: sum(n["status"] == s for n in m["nodes"]) for s in STATUSES}
    print(f"# {m['title']}  (project: {m['project']})")
    print("  " + ", ".join(f"{v} {k}" for k, v in counts.items() if v))
    stamps = [s for n in m["nodes"] for s in (n["opened"], n["resolved"]) if s and s.get("commit")]
    if stamps:
        last = max(stamps, key=lambda s: s["at"])
        since = git("rev-list", "--count", f"{last['commit']}..HEAD", check=False)
        print(f"  last recorded commit: {last['commit'][:7]} ({last['at']}); "
              f"{since or '?'} commits since. Review: git log --oneline {last['commit'][:7]}..HEAD")
    print()
    for n in m["nodes"]:
        print(f"{n['id']:<4} {n['status']:<9} {n['question']}")
        for e in parents.get(n["id"], []):
            print(f"     <- {e['from']}: {e['decision']}")
        if n.get("finding"):
            print(f"     finding: {n['finding']}")
        for d in n["docs"]:
            print(f"     doc: {d['ref']}")


def cmd_view(a):
    root = repo_root()
    assets = Path(__file__).resolve().parents[1] / "assets"
    html = (assets / "viewer.html").read_text(encoding="utf-8")
    dagre = (assets / "dagre.min.js").read_text(encoding="utf-8")
    notices = "\n".join(p.read_text(encoding="utf-8") for p in sorted(assets.glob("*.LICENSE")))
    html = html.replace('<script src="dagre.min.js"></script>', f"<script>/*{notices}*/\n{dagre}</script>")
    with locked(root):
        data = load(root)
        data.pop("viewer_url", None)
        # A question can contain a literal closing script tag.
        payload = json.dumps(data).replace("<", "\\u003c")
        path = Path(git("rev-parse", "--absolute-git-dir")) / "research-map.html"
        with tempfile.NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as f:
            f.write(html.replace("<!--map-json-->", payload, 1))
        os.replace(f.name, path)
    print(path)


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init", help="create the map with a root question (Q1)")
    s.add_argument("question")
    s.add_argument("--title", help="project title shown in the viewer (default: the question)")
    s.add_argument("--project", help="project id (default: repo folder name)")
    s.add_argument("--viewer-url", help=argparse.SUPPRESS)
    s.set_defaults(fn=cmd_init)

    s = sub.add_parser("ask", help="add a new question that follows from a decision")
    s.add_argument("question")
    s.add_argument("--from", dest="parents", action="append", required=True, metavar="QID",
                   help="parent question; repeat for several parents")
    s.add_argument("--decision", required=True, help="one line: what was decided and why")
    s.add_argument("--status", choices=STATUSES, default="active")
    s.set_defaults(fn=cmd_ask)

    s = sub.add_parser("status", help="change a question's status")
    s.add_argument("id")
    s.add_argument("status", choices=STATUSES)
    s.add_argument("--finding", help="one line: the answer or why it is a dead end")
    s.set_defaults(fn=cmd_status)

    s = sub.add_parser("link", help="attach a doc (repo path or URL) to a question")
    s.add_argument("id")
    s.add_argument("ref")
    s.add_argument("--title")
    s.set_defaults(fn=cmd_link)

    s = sub.add_parser("show", help="print a short text view of the map")
    s.set_defaults(fn=cmd_show)

    s = sub.add_parser("view", help="refresh the private offline HTML snapshot and print its path")
    s.set_defaults(fn=cmd_view)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
