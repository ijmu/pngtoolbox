#!/usr/bin/env python3
"""Compare remote main blob SHAs (GitHub MCP) with local e480c73 tree SHAs."""
import json
import re
import subprocess

FILES = subprocess.run(["git", "diff", "--name-only", "e480c73", "HEAD"],
                       capture_output=True, text=True, check=True).stdout.split()


def remote_sha(path):
    out = subprocess.run(
        ["/opt/hatch/bin/github", "call-read-tool", "--name", "get_file_contents",
         "--arguments-json", json.dumps({"owner": "ijmu", "repo": "pngtoolbox",
                                         "path": path, "ref": "main"})],
        capture_output=True, text=True, timeout=180)
    m = re.search(r"SHA: ([0-9a-f]{40})", out.stdout)
    return m.group(1) if m else None


def local_sha(ref, path):
    out = subprocess.run(["git", "rev-parse", f"{ref}:{path}"],
                         capture_output=True, text=True)
    return out.stdout.strip() if out.returncode == 0 else None


mismatch = []
for f in FILES:
    r = remote_sha(f)
    base = local_sha("e480c73", f)
    status = "new-file" if base is None else ("MATCH" if r == base else "DIFF")
    if status == "DIFF":
        mismatch.append(f)
    print(f"{f:52s} {status} remote={r} base={base}")
print("mismatches:", mismatch)
