#!/usr/bin/env python3
"""Sanitize a Machine Map data.js snapshot for public release.

Reads an existing data.js (for example from git history), removes private
roots, files and directories, rewrites every path as a public relative label,
recomputes the domain and site totals and writes a clean data.js.

Usage:
    python3 build/sanitize_data.py <input.js> <output.js>
"""
import json
import os
import re
import sys

HOME = os.path.expanduser("~")
REPO = os.path.join(HOME, "STCEJORP")

# roots that never belong in the public index
DROP_ROOTS = {"~/.cert", "~/.vscode"}

SENSITIVE_DIRS = {
    ".cert", ".config", ".vscode", ".ssh", ".gnupg", "nm-openvpn",
    "Code", "google-chrome", "google-chrome-for-testing",
    "google-chrome-headless", "chromium", "mozilla", "JetBrains",
    "Postman", "gcloud", "evolution", "dconf", "images", "IOS", "QEMU",
}

SENSITIVE_FILE = re.compile(
    r"(mafuleti|luwi|protonvpn|openvpn|"
    r"\.pem$|\.ca$|\.key$|\.crt$|\.p12$|\.pfx$|"
    r"\.qcow2$|\.image$|\.md5sum$|"
    r"\.swp$|\.swo$|\.swn$|~$|"
    r"startup-config|^a\.out$|^id_rsa)",
    re.I,
)


def sensitive_path(p):
    parts = str(p).replace("\\", "/").split("/")
    for seg in parts:
        if seg in SENSITIVE_DIRS:
            return True
    return bool(SENSITIVE_FILE.search(parts[-1]))


def public_path(p):
    p = str(p).replace("\\", "/")
    if p == REPO:
        return ""
    if p.startswith(REPO + "/"):
        return p[len(REPO) + 1:]
    if p.startswith(HOME + "/"):
        return "~/" + p[len(HOME) + 1:]
    return p.lstrip("/")


def main():
    if len(sys.argv) != 3:
        print("usage: sanitize_data.py <input.js> <output.js>")
        return 2
    raw = open(sys.argv[1], encoding="utf-8").read()
    data = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])

    dropped_roots = 0
    dropped_items = 0
    files = []
    for dom in data.get("domains", []):
        kept = []
        for r in dom.get("roots", []):
            rel = r.get("rel") or public_path(r.get("root", ""))
            if rel in DROP_ROOTS:
                dropped_roots += 1
                continue
            r["root"] = rel
            r["rel"] = rel
            its = [it for it in r.get("items", []) if not sensitive_path(it.get("p", ""))]
            dropped_items += len(r.get("items", [])) - len(its)
            r["items"] = its
            kept.append(r)
        dom["roots"] = kept
        dom["size"] = sum(r.get("size", 0) for r in kept)
        dom["files"] = sum(r.get("files", 0) for r in kept)
        dom["items"] = sum(len(r.get("items", [])) for r in kept)

    for f in data.get("files", []):
        p = public_path(f.get("p", ""))
        if sensitive_path(p):
            continue
        f["p"] = p
        files.append(f)
    data["files"] = files
    data["root"] = "STCEJORP"
    data["totals"] = {
        "domains": len(data.get("domains", [])),
        "files": sum(d.get("files", 0) for d in data.get("domains", [])),
        "size": sum(d.get("size", 0) for d in data.get("domains", [])),
    }

    with open(sys.argv[2], "w", encoding="utf-8") as fh:
        fh.write("window.MACHINE_DATA = ")
        json.dump(data, fh, separators=(",", ":"))
        fh.write(";\n")
    print("wrote", sys.argv[2],
          "roots", sum(len(d["roots"]) for d in data["domains"]),
          "dropped roots", dropped_roots,
          "dropped items", dropped_items,
          "totals", data["totals"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
