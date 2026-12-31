#!/usr/bin/env python3
"""Scan selected machine roots and emit machine-map/data.js (window.MACHINE_DATA)."""
import os, json, time, datetime, sys, re

HOME = os.path.expanduser("~")
REPO = os.path.join(HOME, "STCEJORP")

# domain key -> list of (root, max_depth, max_entries)
ROOTS = {
    "programming": [
        (f"{REPO}/C++", 2, 120),
        (f"{REPO}/PYTHON", 2, 160),
        (f"{REPO}/CYCLE", 1, 120),
        (f"{HOME}/C PROGRAMMING", 2, 60),
        (f"{HOME}/Helidon", 2, 80),
        (f"{HOME}/IdeaProjects", 2, 80),
        (f"{REPO}/First_projects", 2, 100),
    ],
    "blockchain": [
        (f"{REPO}/BLOCKCHAIN", 3, 200),
    ],
    "cybersecurity": [
        (f"{REPO}/HACKERVERSE", 2, 60),
        (f"{HOME}/GNS3", 2, 100),
    ],
    "ai-ml": [
        (f"{REPO}/CYCLE/S3/MACHINE-LEARNING", 3, 220),
        (f"{REPO}/AI", 2, 80),
        (f"{REPO}/OPENVINO-LABS", 3, 160),
        (f"{REPO}/DATACAMP", 2, 100),
        (f"{REPO}/LLM's AVAJ", 2, 60),
        (f"{HOME}/DeepSpeech", 2, 80),
        (f"{HOME}/LANGCHAIN", 2, 80),
    ],
    "devops": [
        (f"{REPO}/DEVOPS", 2, 120),
        (f"{HOME}/BASH", 2, 100),
        (f"{HOME}/auto-cpufreq", 2, 80),
        (f"{HOME}/.config", 2, 120),
    ],
    "mobile-dev": [
        (f"{REPO}/MOBILE-DEV", 3, 200),
        (f"{REPO}/CYCLE/S3/MOBILE-DEV", 3, 200),
        (f"{HOME}/AndroidStudioProjects", 3, 200),
    ],
    "web-dev": [
        (f"{REPO}/CYCLE/S3/DEV-WEB-FRONT", 3, 200),
        (f"{HOME}/templates", 2, 60),
    ],
    "linux-os": [
        (f"{REPO}/LINUX", 1, 40),
        (f"{REPO}/CYCLE/linux", 3, 160),
        (f"{REPO}/CYCLE/os", 3, 160),
        (f"{HOME}/Ubuntu-Hyprland", 2, 80),
    ],
    "networking": [
        (f"{REPO}/CISCO COURSE", 3, 180),
        (f"{REPO}/CYCLE/networking", 3, 180),
        (f"{HOME}/GNS3", 1, 60),
    ],
    "data-sql": [
        (f"{REPO}/SQL", 3, 200),
        (f"{HOME}/DATASETS", 2, 40),
        (f"{HOME}/scikit_learn_data", 2, 20),
        (f"{HOME}/Ela-Python", 2, 100),
        (f"{HOME}/ELA-PYTHON", 2, 80),
    ],
    "research": [
        (f"{REPO}/IEEE", 3, 160),
        (f"{REPO}/JOURNALS", 3, 160),
        (f"{REPO}/RESEARCH", 2, 60),
        (f"{REPO}/QUANTUM", 2, 40),
        (f"{HOME}/LEARNING", 2, 120),
        (f"{HOME}/LEARNINGS", 2, 120),
    ],
    "projects": [
        (f"{REPO}/Stage", 3, 180),
        (f"{REPO}/TRADING", 3, 140),
        (f"{REPO}/ZASAM", 3, 140),
        (f"{HOME}/MQL5", 2, 100),
        (f"{HOME}/MQL5-AI", 2, 100),
        (f"{REPO}/New Folder", 2, 100),
    ],
}

DOMAIN_META = {
    "programming": ("Programming", "Systems languages, OOP coursework, and language toolchains."),
    "blockchain": ("Blockchain", "Distributed ledgers, e-voting, post-quantum crypto, and course material."),
    "cybersecurity": ("Cybersecurity", "Packet analysis, credential labs, network simulation, and CTF practice."),
    "ai-ml": ("AI and machine learning", "S3 course, computer vision labs, OpenVINO notebooks, and AI engineering."),
    "devops": ("DevOps and infrastructure", "Containers, shell tooling, CI notes, and machine configuration."),
    "mobile-dev": ("Mobile development", "Jetpack Compose lessons, Kotlin labs, and Android projects."),
    "web-dev": ("Web development", "Front-end coursework, PHP templates, and browser reference books."),
    "linux-os": ("Linux and operating systems", "Course images, kernel and OS coursework, and a desktop environment."),
    "networking": ("Networking", "Cisco routing coursework, packet capture labs, and GNS3 topologies."),
    "data-sql": ("Data and databases", "SQL labs, datasets, and numerical analysis notebooks."),
    "research": ("Research and reading", "IEEE papers, journals, quantum reading, and course collections."),
    "projects": ("Personal projects", "Internships, trading systems, student work, and experiments."),
}

SKIP_NAMES = {".git", "node_modules", "__pycache__", ".venv", "venv", ".gradle",
               ".idea", ".m2", "build", ".cache", ".npm", ".next", "target",
               ".cert", ".config", ".vscode", ".ssh", ".gnupg", "nm-openvpn",
               "Code", "google-chrome", "google-chrome-for-testing",
               "google-chrome-headless", "chromium", "mozilla", "JetBrains",
               "Postman", "gcloud", "evolution", "dconf"}

# File names that must never enter the public index: personal documents,
# VPN material, editor swap files, disks and device images.
SENSITIVE_FILE = re.compile(
    r"(mafuleti|luwi|protonvpn|openvpn|"
    r"\.pem$|\.ca$|\.key$|\.crt$|\.p12$|\.pfx$|"
    r"\.qcow2$|\.image$|\.md5sum$|"
    r"\.swp$|\.swo$|\.swn$|~$|"
    r"startup-config|^a\.out$|^id_rsa)",
    re.I,
)


def is_sensitive_name(name):
    return bool(SENSITIVE_FILE.search(name))


def public_path(p):
    """Path as the public site stores it: never an absolute home path."""
    p = os.path.normpath(p)
    if p == REPO:
        return ""
    if p.startswith(REPO + os.sep):
        return os.path.relpath(p, REPO).replace(os.sep, "/")
    if p.startswith(HOME + os.sep):
        return "~/" + os.path.relpath(p, HOME).replace(os.sep, "/")
    return os.path.basename(p)


def walk(root, max_depth, max_entries):
    """Return list of entries with relative path, size, mtime, is_dir."""
    out = []
    root = os.path.normpath(root)
    if not os.path.isdir(root):
        return out
    base_depth = root.rstrip("/").count("/")
    for dirpath, dirnames, filenames in os.walk(root):
        depth = dirpath.rstrip("/").count("/") - base_depth
        if depth >= max_depth:
            dirnames[:] = []
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in SKIP_NAMES and not d.startswith(".git")
            and not (d == "images" and "GNS3" in dirpath)
            and not (d in ("IOS", "QEMU") and "GNS3" in dirpath)
        )
        for d in dirnames:
            p = os.path.join(dirpath, d)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            out.append({"p": os.path.relpath(p, root), "n": d, "s": 0, "m": st.st_mtime,
                        "d": True, "c": count_children(p)})
        for f in filenames:
            if f in SKIP_NAMES or is_sensitive_name(f):
                continue
            p = os.path.join(dirpath, f)
            try:
                st = os.lstat(p)
            except OSError:
                continue
            if not os.path.isfile(p):
                continue
            out.append({"p": os.path.relpath(p, root), "n": f, "s": st.st_size,
                        "m": st.st_mtime, "d": False})
        if len(out) >= max_entries:
            break
    out.sort(key=lambda e: (not e["d"], e["p"].lower()))
    return out[:max_entries]


def count_children(path):
    try:
        n = sum(len(f) + len(d) for _, d, f in os.walk(path))
    except OSError:
        n = 0
    return n


def dir_stats(path):
    total = 0
    files = 0
    dirs = 0
    for dirpath, dirnames, filenames in os.walk(path):
        dirs += len(dirnames)
        for f in filenames:
            try:
                total += os.lstat(os.path.join(dirpath, f)).st_size
                files += 1
            except OSError:
                pass
    return total, files, dirs


data = {"generated": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "root": "STCEJORP", "domains": [], "files": []}

recent = []
for key, roots in ROOTS.items():
    label, blurb = DOMAIN_META[key]
    entries = []
    for (root, depth, cap) in roots:
        if not os.path.isdir(root):
            continue
        total, nfiles, ndirs = dir_stats(root)
        rel = os.path.relpath(root, REPO) if root.startswith(REPO) else "~/" + os.path.relpath(root, HOME)
        entries.append({
            "root": rel,
            "rel": rel,
            "name": os.path.basename(root) or root,
            "size": total, "files": nfiles, "dirs": ndirs,
            "items": walk(root, depth, cap),
        })
        for e in entries[-1]["items"]:
            if not e["d"]:
                recent.append({"d": key, "n": e["n"], "p": public_path(os.path.join(root, e["p"])),
                               "s": e["s"], "m": e["m"]})
    data["domains"].append({
        "key": key, "label": label, "blurb": blurb,
        "roots": entries,
        "size": sum(r["size"] for r in entries),
        "files": sum(r["files"] for r in entries),
        "items": sum(len(r["items"]) for r in entries),
    })

recent.sort(key=lambda e: e["m"], reverse=True)
data["files"] = recent[:1200]
data["totals"] = {
    "domains": len(data["domains"]),
    "files": sum(d["files"] for d in data["domains"]),
    "size": sum(d["size"] for d in data["domains"]),
}

out_path = sys.argv[1]
with open(out_path, "w") as fh:
    fh.write("window.MACHINE_DATA = ")
    json.dump(data, fh, separators=(",", ":"))
    fh.write(";\n")
print("wrote", out_path, os.path.getsize(out_path), "bytes")
print("totals", data["totals"])
