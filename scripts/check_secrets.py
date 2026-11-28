#!/usr/bin/env python3
"""Fail if a real credential is about to be committed (or already is in the repo).

    python scripts/check_secrets.py            # staged changes (what the pre-commit hook runs)
    python scripts/check_secrets.py --tree     # every tracked file as it is now
    python scripts/check_secrets.py --history  # every added line in every commit

It never prints a matched value, only path:line and which rule fired, so its own
output is safe to paste anywhere. If a hit is a deliberate false positive, put
`secret-check: allow` on that line. Placeholders such as REDACTED are fine.
"""
import re
import subprocess
import sys

SHAPES = re.compile(
    r"(?<![A-Za-z0-9])(sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}"
    r"|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|xox[abp]-[A-Za-z0-9-]{10,})"
)
PRIVATE = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")
NAME = r"(?:api[_-]?key|apikey|secret|token|password|passwd|bearer|torbox|tmdb|omdb|fanart|rpdb|tvdb|paypal)"
ASSIGN = re.compile(r"(?i)" + NAME + r"[A-Za-z0-9_]*[\"']?\s*[:=]\s*[\"']([A-Za-z0-9_.\-]{8,})[\"']")
PLACEHOLDER = re.compile(r"(?i)^(redacted|your[_-].*|.*example.*|.*placeholder.*|changeme|x{4,}.*|none|null|test|dummy|fake.*|.*_here|[a-z]+(-[a-z]+)+)$")
ID = re.compile(
    r"(?<![0-9A-Fa-f-])([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}|[0-9a-f]{32})(?![0-9A-Fa-f-])"
)
CONTEXT = re.compile(r"(?i)(torbox|tmdb|omdb|fanart|rpdb|tvdb|api[_ -]?key|token|secret|credential|password)")
ALLOW = "secret-check: allow"
SKIP_PATHS = re.compile(
    r"(^|/)(yarn\.lock|package-lock\.json|node_modules/|scripts/check_secrets\.py$)"
    r"|\.(png|jpe?g|gif|webp|ico|svg|woff2?|ttf|mp4|zip|gz|pack)$"
)


def check_line(text):
    if ALLOW in text:
        return []
    hits = []
    if SHAPES.search(text):
        hits.append("provider-token-shape")
    if PRIVATE.search(text):
        hits.append("private-key-block")
    for m in ASSIGN.finditer(text):
        if not PLACEHOLDER.match(m.group(1)):
            hits.append("key-assigned-a-literal")
            break
    if CONTEXT.search(text) and ID.search(text):
        hits.append("id-shaped-value-next-to-key-name")
    return hits


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, errors="replace").stdout


def scan_patch(patch):
    findings, path, label, lineno = [], None, "", 0
    for raw in patch.splitlines():
        if raw.startswith("commit:"):
            label = raw[7:]
        elif raw.startswith("+++ "):
            path = raw[6:] if raw.startswith("+++ b/") else None
        elif raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            lineno = int(m.group(1)) - 1 if m else 0
        elif raw.startswith("+") and not raw.startswith("+++"):
            lineno += 1
            if path and not SKIP_PATHS.search(path):
                for hit in check_line(raw[1:]):
                    findings.append((path, lineno, hit, label))
    return findings


def scan_tree():
    findings = []
    for path in git("ls-files").splitlines():
        if SKIP_PATHS.search(path):
            continue
        try:
            with open(path, "rb") as fh:
                blob = fh.read(1_000_001)
        except OSError:
            continue
        if len(blob) > 1_000_000 or b"\0" in blob:
            continue
        for n, line in enumerate(blob.decode("utf8", "replace").splitlines(), 1):
            for hit in check_line(line):
                findings.append((path, n, hit, ""))
    return findings


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--staged"
    if mode == "--staged":
        findings = scan_patch(git("diff", "--cached", "-U0", "--no-color", "--diff-filter=ACMR"))
    elif mode == "--history":
        findings = scan_patch(git("log", "--all", "-p", "-U0", "--no-color", "--format=commit:%h"))
    elif mode == "--tree":
        findings = scan_tree()
    else:
        print(__doc__)
        return 2
    if not findings:
        print(f"check_secrets {mode}: clean")
        return 0
    print(f"check_secrets {mode}: {len(findings)} possible credential(s). Values are not printed.")
    for path, line, rule, label in findings:
        print(f"  {path}:{line}  {rule}" + (f"  (commit {label})" if label else ""))
    print("Replace real values with REDACTED, or add 'secret-check: allow' to a deliberate false positive.")
    print("If a real key was ever committed, treat it as compromised: rotate it, do not just delete it.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
