"""Read only localization data. Never load scripts from a mod."""

import argparse
import hashlib
import json
import re
import zipfile
from io import BytesIO
from pathlib import Path

from tools.check import ROOT, unique_object

MOD = "mods/ProjectALifeNPCs"
DEFAULT = ROOT / "upstream/3803984183"
STEAM = Path("C:/Program Files (x86)/Steam/steamapps/workshop/content/108600/3803984183")
EN = "42.20/media/lua/shared/Translate/EN"
NAMES = ("IG_UI.json", "ItemName.json", "Sandbox.json", "UI.json")
TOKENS = re.compile(r"%[1-9]\d*|%[sdf]|\{[\w.]+\}|<[^<>\n]+>")


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf8",
        newline="\n",
    )


def flat(raw):
    obj = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_object)
    if not isinstance(obj, dict) or any(
        not isinstance(v, str) or not v.strip() or "\0" in v for v in obj.values()
    ):
        raise ValueError("Expected a flat dictionary of nonempty strings")
    return obj


def compatible(source, value):
    return sorted(TOKENS.findall(source)) == sorted(TOKENS.findall(value))


def dialogue(name, text):
    block = ""
    for line in text.splitlines():
        if line and not line[0].isspace():
            block = line.strip()
        match = re.fullmatch(r"\s+(t\.(?:[\w-]+\.)*\d+)\s+(.+)", line)
        if match:
            yield f"{name}|{block}|{match[1]}", match[2]


def extract(base):
    hashes = {}

    def read(name):
        raw = (base / name).read_bytes()
        hashes[name] = hashlib.sha256(raw).hexdigest()
        return raw

    info = read("42.20/mod.info").decode("utf-8-sig").splitlines()
    if "id=ProjectALifeNPCs" not in info:
        raise ValueError("Wrong mod ID")
    version = next(line.split("=", 1)[1] for line in info if line.startswith("modversion="))
    ui = {name: flat(read(f"{EN}/{name}")) for name in NAMES}
    lines = {}
    for path in sorted((base / "common/alife_runtime").rglob("*.alife")):
        name = path.relative_to(base).as_posix()
        for key, value in dialogue(name, read(name).decode("utf-8-sig")):
            if key in lines:
                raise ValueError(f"Duplicate dialogue: {key}")
            lines[key] = value
    if not lines:
        raise ValueError("Missing dialogue")
    return {"version": version, "workshop": "3803984183", "sha256": hashes}, ui, lines


def candidates(folder, ui):
    result = {}
    for name in NAMES:
        path = folder / name
        if not path.is_file():
            continue
        if path.is_symlink():
            raise ValueError(f"Unexpected link: {path}")
        values = flat(path.read_bytes())
        accepted = {
            k: v
            for k, v in values.items()
            if k in ui[name] and v != ui[name][k] and compatible(ui[name][k], v)
        }
        print(name, len(accepted), "candidates, rejected", len(values) - len(accepted))
        result[name] = accepted
    if not any(result.values()):
        raise ValueError("No matching JSON translations")
    return result


def game_dialogue(translated):
    result = {}
    seen = set()
    for key, value in translated.items():
        path, block, field = key.split("|")
        kind, identifier = block.split(" ")
        parts = (Path(path).stem, kind, identifier, field)
        game_key = "IGUI_PALRU_" + "_".join(parts).replace(".", "_")
        if game_key.lower() in seen or not re.fullmatch(r"[a-zA-Z0-9_]+", game_key):
            raise ValueError(f"Invalid or ambiguous key: {key}")
        seen.add(game_key.lower())
        result[game_key] = value
    return result


def review_data(ui, checked, lines, translated, index):
    people = dict(
        re.findall(r"^person (vp_\d+)\s+idx.arch .*?\s+idx.sex ([mf])", index, re.MULTILINE)
    )
    rows = []
    for name, source in ui.items():
        for key, en in source.items():
            ru = checked.get(name, {}).get(key)
            rows.append((name, key, en, ru, None))
    for key, en in lines.items():
        block = key.split("|")[1]
        group, identifier = block.split(" ")
        sex = people[identifier.split(".")[0]] if group == "node" else None
        rows.append((group + ".json", key, en, translated[key], sex))
    return [
        {"file": file, "key": key, "en": en, "ru": ru, "speaker": sex}
        for file, key, en, ru, sex in sorted(rows)
    ]


def package(checked):
    base = "ProjectALifeRU/42/"
    shared = base + "media/lua/shared/"
    files = {
        "ProjectALifeRU/common/": b"",
        "INSTALL-RU.txt": (ROOT / "docs/MULTIPLAYER.txt").read_bytes(),
        base + "mod.info": (ROOT / "runtime/mod.info").read_bytes(),
        shared + "ProjectALifeRU/VisitorDialogue.lua": (
            ROOT / "runtime/VisitorDialogue.lua"
        ).read_bytes(),
    }
    for name in NAMES:
        body = json.dumps(checked[name], ensure_ascii=False, indent=2, sort_keys=True)
        files[shared + "Translate/RU/" + name] = (body + "\n").encode()
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, body in sorted(files.items()):
            info = zipfile.ZipInfo(name)
            info.create_system = 3
            info.external_attr = (0o40755 << 16 | 16) if info.is_dir() else 0o100644 << 16
            archive.writestr(info, body, compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(buffer) as archive:
        if archive.namelist() != sorted(files) or any(
            archive.read(name) != body for name, body in files.items()
        ):
            raise ValueError("Invalid archive")
    output = ROOT / "dist/ProjectALifeRU-0.1.0-mp-test3.zip"
    output.parent.mkdir(exist_ok=True)
    output.write_bytes(buffer.getvalue())
    digest = hashlib.sha256(buffer.getvalue()).hexdigest()
    output.with_suffix(".zip.sha256").write_text(
        f"{digest}  {output.name}\n", encoding="ascii", newline="\n"
    )
    print(output, digest)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, default=DEFAULT if DEFAULT.exists() else STEAM)
    parser.add_argument("--ru", type=Path)
    parser.add_argument("--review", action="store_true")
    exports = parser.add_mutually_exclusive_group()
    exports.add_argument("--export-ui", action="store_true")
    exports.add_argument("--export-preview", action="store_true")
    exports.add_argument("--package", action="store_true")
    args = parser.parse_args()
    manifest, ui, lines = extract(args.source / MOD)
    pin = ROOT / "manifests/source.json"
    save(ROOT / "work/source.json", manifest)
    if json.loads(pin.read_text(encoding="utf8")) != manifest:
        raise ValueError("Source changed. Review version and hashes in a separate branch.")
    work = ROOT / "work"
    save(work / "english.json", {"ui": ui, "dialogue": lines})
    checked = {}
    for name, source in ui.items():
        path = ROOT / "translations/ui" / name
        ru = flat(path.read_bytes()) if path.exists() else {}
        bad = [
            k
            for k, v in ru.items()
            if k not in source or v == source[k] or not compatible(source[k], v)
        ]
        if bad:
            raise ValueError(f"{name}: {bad}")
        if ru:
            checked[name] = ru
        print(name, len(ru), "/", len(source))
    translated = {}
    for group in ("node", "question", "pool"):
        path = ROOT / "translations/dialogue" / f"{group}.json"
        for key, value in flat(path.read_bytes()).items():
            if key not in lines or not key.split("|")[1].startswith(group + " "):
                raise ValueError(f"Unknown or misplaced dialogue: {key}")
            if len(value.splitlines()) != 1 or not compatible(lines[key], value):
                raise ValueError(f"Invalid dialogue: {key}")
            translated[key] = value
    if missing := lines.keys() - translated.keys():
        raise ValueError(f"Missing dialogue: {sorted(missing)[:5]}")
    print("Dialogue", len(translated), "/", len(lines))
    entries = game_dialogue(translated)
    if args.review:
        index = args.source / MOD / "common/alife_runtime/visitors/index.alife"
        rows = review_data(ui, checked, lines, translated, index.read_text(encoding="utf-8-sig"))
        save(work / "review/current.json", rows)
        print("Review rows:", len(rows), "Original only:", sum(r["ru"] is None for r in rows))
    if args.export_preview or args.package:
        from tools.lua_strings import validate

        name = "IG_UI.json"
        extra = validate(
            args.source / MOD / "42.20/media/lua", ROOT / "translations/lua.json", ui[name]
        )
        print("Lua", len(extra))
        checked[name].update(extra)
        ui_values = checked["IG_UI.json"]
        if entries.keys() & ui_values.keys():
            raise ValueError("Dialogue and UI key collision")
        ui_values.update(entries)
    if args.package:
        package(checked)
    if args.export_ui or args.export_preview:
        out = ROOT / "dist" / ("dialogue-preview" if args.export_preview else "ui-preview")
        out.mkdir(parents=True, exist_ok=False)
        for name, values in checked.items():
            save(out / "42/media/lua/shared/Translate/RU" / name, values)
        if args.export_preview:
            script = out / "42/media/lua/shared/ProjectALifeRU/VisitorDialogue.lua"
            script.parent.mkdir(parents=True)
            script.write_bytes((ROOT / "runtime/VisitorDialogue.lua").read_bytes())
    if args.ru:
        save(work / "candidates.json", candidates(args.ru, ui))


if __name__ == "__main__":
    main()
