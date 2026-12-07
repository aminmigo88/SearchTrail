"""Stage the portable WebExtension for Chromium testing before Samsung packaging."""
import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "extension"
OUTPUT = ROOT / "dist" / "chromium"


def build():
    safari = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    content = safari["content_scripts"]
    guard = next(entry for entry in content if "page-hook.js" in entry["js"])
    # Chrome runs the hook in MAIN, where it can see the page's window.open.
    # Only the isolated scripts get extension APIs or access to extension storage.
    scripts = []
    for entry in content:
        if entry is guard:
            scripts.append({**entry, "js": [name for name in entry["js"] if name != "page-hook.js"]})
            scripts.append({**entry, "js": ["page-main.js"], "world": "MAIN"})
        else:
            scripts.append(entry)
    hosts = [permission for permission in safari["permissions"] if "://" in permission]
    manifest = {
        "manifest_version": 3,
        "name": safari["name"],
        "version": safari["version"],
        "description": safari["description"],
        "permissions": [permission for permission in safari["permissions"] if permission not in hosts],
        "host_permissions": hosts,
        "incognito": "not_allowed",
        "icons": safari["icons"],
        "action": safari["browser_action"],
        "background": {"service_worker": "worker.js"},
        "content_scripts": scripts,
    }
    OUTPUT.mkdir(parents=True, exist_ok=True)
    assets = []
    for source in sorted(SOURCE.rglob("*")):
        if source.is_file() and source.name not in {"manifest.json", "page-hook.js"}:
            name = source.relative_to(SOURCE)
            (OUTPUT / name).parent.mkdir(parents=True, exist_ok=True)
            copyfile(source, OUTPUT / name)
            assets.append(name)
    hook = (SOURCE / "page-hook.js").read_text(encoding="utf-8")
    worker_imports = ", ".join(json.dumps(name) for name in safari["background"]["scripts"])
    generated = {
        "worker.js": f"importScripts({worker_imports});\n",
        "page-main.js": "(() => {\n" + hook + "\nsearchTrailPageHook();\n})();\n",
        "manifest.json": json.dumps(manifest, indent=2) + "\n",
    }
    for name, data in generated.items():
        (OUTPUT / name).write_text(data, encoding="utf-8")
    archive = OUTPUT.parent / f"SearchTrail-{manifest['version']}-chromium.zip"
    with ZipFile(archive, "w", ZIP_DEFLATED) as bundle:
        for name in [*assets, *generated]:
            bundle.write(OUTPUT / name, name)
    print(f"Built {archive.name} and unpacked extension in {OUTPUT}")


if __name__ == "__main__":
    build()
