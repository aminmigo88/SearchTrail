"""Build SearchTrail for Chromium or Firefox from the shared Safari extension sources."""
import argparse
import json
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "extension"


def build(target):
    output = ROOT / "dist" / target
    safari = json.loads((SOURCE / "manifest.json").read_text(encoding="utf-8"))
    content = safari["content_scripts"]
    guard = next(entry for entry in content if "page-hook.js" in entry["js"])
    # Both targets run the hook in MAIN, where it can see the page's window.open.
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
    if target == "firefox":
        # MV2 keeps HTTP(S) host permissions granted at install time. Firefox uses
        # an event page rather than Chromium's MV3 service worker.
        manifest = {
            **safari,
            "content_scripts": scripts,
            "incognito": "not_allowed",
            "browser_specific_settings": {
                "gecko": {
                    "id": "searchtrail@aminmigo88.github.io",
                    "strict_min_version": "140.0",
                    "data_collection_permissions": {"required": ["none"]},
                },
                "gecko_android": {"strict_min_version": "142.0"},
            },
        }
    output.mkdir(parents=True, exist_ok=True)
    assets = []
    for source in sorted(SOURCE.rglob("*")):
        if source.is_file() and source.name not in {"manifest.json", "page-hook.js"}:
            name = source.relative_to(SOURCE)
            (output / name).parent.mkdir(parents=True, exist_ok=True)
            copyfile(source, output / name)
            assets.append(name)
    hook = (SOURCE / "page-hook.js").read_text(encoding="utf-8")
    generated = {
        "page-main.js": "(() => {\n" + hook + "\nsearchTrailPageHook();\n})();\n",
        "manifest.json": json.dumps(manifest, indent=2) + "\n",
    }
    if target == "chromium":
        worker_imports = ", ".join(json.dumps(name) for name in safari["background"]["scripts"])
        generated["worker.js"] = f"importScripts({worker_imports});\n"
    for name, data in generated.items():
        (output / name).write_text(data, encoding="utf-8")
    suffix = "firefox-android-unsigned.xpi" if target == "firefox" else "chromium.zip"
    archive = output.parent / f"SearchTrail-{manifest['version']}-{suffix}"
    with ZipFile(archive, "w", ZIP_DEFLATED) as bundle:
        for name in [*assets, *generated]:
            bundle.write(output / name, name)
    print(f"Built {archive.name} and unpacked extension in {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["firefox", "chromium"])
    build(parser.parse_args().target)
