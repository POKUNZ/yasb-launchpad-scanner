"""Add installed Steam/Epic games to the YASB 2.x Launchpad (unofficial)."""
import argparse, json, os, re, shutil, subprocess, tempfile, time
from pathlib import Path

SKIP = ("steamworks common", "proton", "steam linux runtime", "steamvr")


def steam_root():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam") as k:
            return Path(winreg.QueryValueEx(k, "SteamPath")[0])
    except (ImportError, OSError):
        return Path(r"C:\Program Files (x86)\Steam")


def vdf_value(text, key):
    return [v.replace("\\\\", "\\") for v in re.findall(rf'"{key}"\s+"((?:\\.|[^"\\])*)"', text)]


def steam_icon(root, appid):
    cache = root / "appcache" / "librarycache"
    old = cache / f"{appid}_icon.jpg"
    if old.is_file():
        return old
    # newer Steam: the small icon is the jpg named with a 40-char hash
    return next((p for p in (cache / appid).glob("*.jpg") if re.fullmatch(r"[0-9a-f]{40}", p.stem)), None)


def steam_games(root):
    libs = {root}
    vdf = root / "steamapps" / "libraryfolders.vdf"
    if vdf.is_file():
        libs.update(Path(p) for p in vdf_value(vdf.read_text("utf-8", "replace"), "path"))
    for lib in libs:
        for acf in (lib / "steamapps").glob("appmanifest_*.acf"):
            text = acf.read_text("utf-8", "replace")
            appid, name = vdf_value(text, "appid"), vdf_value(text, "name")
            if appid and name and not name[0].lower().startswith(SKIP):
                yield name[0], f"steam://rungameid/{appid[0]}", steam_icon(root, appid[0])


def epic_games(manifests):
    for item in manifests.glob("*.item"):
        try:
            d = json.loads(item.read_text("utf-8-sig"))
            if "games" not in d.get("AppCategories", []) or d["AppName"] != d.get("MainGameAppName", d["AppName"]):
                continue  # not a game, or a DLC
            uri = (f"com.epicgames.launcher://apps/{d['CatalogNamespace']}%3A{d['CatalogItemId']}"
                   f"%3A{d['AppName']}?action=launch&silent=true")
            exe = Path(d.get("InstallLocation", "")) / d.get("LaunchExecutable", "")
            yield d["DisplayName"], uri, exe if exe.is_file() else None
        except (ValueError, KeyError, OSError) as e:
            print(f"skip {item.name}: {e}")

JUNK = re.compile(
    r"uninstall|read ?me|\bhelp\b|\bmanuals?\b|documentation|license|release notes|website"
    r"|microsoft edge|administrative tools|odbc data sources|\bmsys2\b|module docs?"
    r"|python .*manuals?|install additional tools|command prompt|developer powershell"
    r"|x64 native tools|x86 native tools|debuggable package manager"
    r"|windows software development kit|windows powershell|powershell ise"
    r"|registry editor|performance monitor|resource monitor|system configuration"
    r"|system information|task scheduler|\bservices\b|steps recorder"
    r"|recovery\s*drive|remote desktop connection|component services|computer management"
    r"|defragment and optimize drives|disk cleanup|memory diagnostics?|iscsi initiator|event viewer"
    r"|windows defender firewall|windows media player|on-screen keyboard|character map"
    r"|math input panel|windows fax|voice\s*access|\bwsl\b|windows tools"
    r"|user guide\b|getting started\b|sample\b|release information|configuraci[oó]n"
    r"|htdocs folder",
    re.I)


def start_apps(folders, exclude, only):
    for folder in folders:
        if not folder.is_dir():
            continue
        for lnk in folder.rglob("*.lnk"):
            name = lnk.stem
            try:
                rel = str(lnk.relative_to(folder))
            except ValueError:
                rel = str(lnk)
            hay = f"{name} {rel}"
            if JUNK.search(name) or JUNK.search(rel):
                continue
            if any(x.lower() in name.lower() for x in exclude):
                continue
            if only and not any(x.lower() in name.lower() for x in only):
                continue
            yield name, str(lnk), lnk


def extract_icons(jobs):
    """Get icons from exe/shortcut files using Windows PowerShell."""
    with tempfile.TemporaryDirectory() as tmp:
        listing = Path(tmp) / "jobs.json"
        listing.write_text(json.dumps(jobs), "utf-8")
        try:
            subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                            str(Path(__file__).with_name("icons.ps1"))],
                           env={**os.environ, "ICON_JOBS": str(listing)}, timeout=300, check=True)
        except (OSError, subprocess.SubprocessError) as e:
            print("icon extraction failed:", e)


def key(title):
    """Compare titles ignoring case, punctuation and trademark signs."""
    return re.sub(r"[\W_]+", "", title.replace("\u2122", "")).casefold()


def main():
    config = Path(os.environ.get("YASB_CONFIG_HOME") or Path.home() / ".config" / "yasb")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--write", action="store_true", help="save changes (default: preview only)")
    ap.add_argument("--group", default="Games")
    ap.add_argument("--config", type=Path, default=config)
    ap.add_argument("--steam", type=Path, default=steam_root())
    ap.add_argument("--epic", type=Path,
                    default=Path(r"C:\ProgramData\Epic\EpicGamesLauncher\Data\Manifests"))
    ap.add_argument("--apps", action="store_true", help="also add Start Menu apps")
    ap.add_argument("--only", nargs="+", default=[], help="only add apps whose name contains one of these (case-insensitive); games are not affected")
    ap.add_argument("--exclude", nargs="*", default=[], help="app names to skip")
    ap.add_argument("--start-menu", type=Path, nargs="*", default=[
        Path(os.environ.get(var, fallback)) / "Microsoft/Windows/Start Menu/Programs"
        for var, fallback in (("PROGRAMDATA", r"C:\ProgramData"), ("APPDATA", str(Path.home() / "AppData/Roaming")))])
    a = ap.parse_args()

    folder = a.config / "launchpad"
    data = folder / "apps.json"
    # a broken apps.json raises here, so it is never overwritten
    apps = json.loads(data.read_text("utf-8-sig")) if data.is_file() else []
    paths = {x.get("path", "") for x in apps}
    titles = {key(x.get("title", "")) for x in apps}
    new_id = int(time.time() * 1000)
    added = []
    by_name = lambda g: g[0].lower()
    found = [(*g, a.group) for g in sorted([*steam_games(a.steam), *epic_games(a.epic)], key=by_name)]
    if a.apps:  # games come first, so a same-named app is skipped
        found += [(*x, "Apps") for x in sorted(start_apps(a.start_menu, a.exclude, a.only), key=by_name)]
    for title, path, icon, group in found:
        if path in paths or key(title) in titles:
            continue
        paths.add(path)
        titles.add(key(title))
        added.append(({"title": title, "path": path, "icon": "", "id": new_id + len(added), "group": group}, icon))
        print("+", title)

    print(f"{len(added)} new item(s)")
    if not added:
        return
    if not a.write:
        print("Preview only. Run again with --write to save.")
        return
    (folder / "icons").mkdir(parents=True, exist_ok=True)
    if data.is_file():
        shutil.copy2(data, data.with_name(f"apps.backup-{new_id}.json"))
    jobs = []
    for entry, icon in added:
        if not icon:
            continue
        ext = ".jpg" if icon.suffix.lower() == ".jpg" else ".png"
        target = (folder / "icons" / f"item_{entry['id']}{ext}").resolve()
        if ext == ".jpg":
            shutil.copy2(icon, target)
            entry["icon"] = str(target)
        else:
            jobs.append({"src": str(icon), "out": str(target), "entry": entry})
    if jobs:
        extract_icons([{"src": j["src"], "out": j["out"]} for j in jobs])
        for j in jobs:
            if os.path.isfile(j["out"]):
                j["entry"]["icon"] = j["out"]
    tmp = data.with_suffix(".tmp")
    tmp.write_text(json.dumps(apps + [e for e, _ in added], indent=2, ensure_ascii=False), "utf-8")
    tmp.replace(data)
    print("Saved", data)


if __name__ == "__main__":
    main()
