"""Assemble the three CannaScope CT V17 OS release packages. Each ZIP = the self-contained
CannaScope_CT_V17.py (which embeds the triple-verified COA Data Cache) + README + requirements +
LICENSE + INSTALL + the two OS-specific run scripts. Nothing else (no caches/.env/temp/logs) bundled."""
import os, re, shutil, zipfile, stat

# Auto-detect the shipped version from the source so the zip names match _gh_release.py's expectation.
_VER = re.search(r'SOFTWARE_VERSION\s*=\s*"([^"]+)"',
                 open("cannascope_ct_v17_src.py", encoding="utf-8").read()).group(1)
SELF = "CannaScope_CT_V17.py"
PKG = "CannaScope CT V17"
COMMON = [(SELF, "CannaScope_CT_V17.py"), ("_rel_README_V17.md", "README.md"),
          ("_rel_requirements.txt", "requirements.txt"), ("_rel_LICENSE", "LICENSE"),
          ("_rel_INSTALL.md", "INSTALL.md")]
assert os.path.exists(SELF)

_SH = ('#!/usr/bin/env bash\n# CannaScope CT V{ver} — {title} ({os}). Double-click or run from a terminal.\n'
       'set -e\ncd "$(dirname "$0")"\npython3 -m venv .venv 2>/dev/null || true\n. .venv/bin/activate\n'
       'python -m pip install -q --upgrade pip >/dev/null 2>&1 || true\npip install -q -r requirements.txt\n')
_BAT = ('@echo off\nREM CannaScope CT V{ver} — {title} (Windows). Double-click or run from a terminal.\n'
        'cd /d "%~dp0"\npython -m venv .venv 2>nul\ncall .venv\\Scripts\\activate.bat\n'
        'python -m pip install -q --upgrade pip >nul 2>&1\npip install -q -r requirements.txt\n')

def sh(osn, kind):
    title = "Statewide Transparency Report" if kind == "sw" else "Consumer Concern Report"
    b = _SH.format(title=title, os=osn, ver=_VER)
    b += ('python CannaScope_CT_V17.py statewide "$@"\n' if kind == "sw" else
          'if [ $# -eq 0 ]; then set -- --example; fi\npython CannaScope_CT_V17.py concern "$@"\n')
    if osn == "macOS":
        b += 'echo; read -n 1 -s -r -p "Done — press any key to close."\n'
    return b

def bat(kind):
    title = "Statewide Transparency Report" if kind == "sw" else "Consumer Concern Report"
    b = _BAT.format(title=title, ver=_VER)
    b += ("python CannaScope_CT_V17.py statewide %*\n" if kind == "sw" else
          'if "%~1"=="" ( python CannaScope_CT_V17.py concern --example ) else ( python CannaScope_CT_V17.py concern %* )\n')
    return b + "pause\n"

OS_SCRIPTS = {
    "Windows": [("run_statewide_report.bat", bat("sw")), ("run_consumer_concern_report.bat", bat("cc"))],
    "macOS":   [("run_statewide_report.command", sh("macOS", "sw")), ("run_consumer_concern_report.command", sh("macOS", "cc"))],
    "Linux":   [("run_statewide_report.sh", sh("Linux", "sw")), ("run_consumer_concern_report.sh", sh("Linux", "cc"))],
}

shutil.rmtree("_rel17", ignore_errors=True)
made = []
for osn, scripts in OS_SCRIPTS.items():
    stage = os.path.join("_rel17", osn, PKG)
    os.makedirs(stage, exist_ok=True)
    for src, dst in COMMON:
        shutil.copyfile(src, os.path.join(stage, dst))
    for fn, content in scripts:
        p = os.path.join(stage, fn)
        with open(p, "w", encoding="utf-8", newline=("\r\n" if fn.endswith(".bat") else "\n")) as f:
            f.write(content)
        if not fn.endswith(".bat"):
            os.chmod(p, os.stat(p).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    zpath = f"CannaScopeCT-V{_VER}-{osn}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for root, _d, files in os.walk(os.path.join("_rel17", osn)):
            for fl in files:
                full = os.path.join(root, fl)
                arc = os.path.relpath(full, os.path.join("_rel17", osn))
                zi = zipfile.ZipInfo(arc); zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = (0o755 if (fl.endswith(".sh") or fl.endswith(".command")) else 0o644) << 16
                with open(full, "rb") as fh:
                    z.writestr(zi, fh.read())
    made.append((zpath, os.path.getsize(zpath)))
shutil.rmtree("_rel17", ignore_errors=True)
for z, sz in made:
    print(f"  wrote {z}  ({sz:,} B)")
