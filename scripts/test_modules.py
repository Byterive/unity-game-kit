#!/usr/bin/env python3
"""Tests for the 2D modules (stdlib only): skill files, module files, gamekit.json switch, doctor check.
Usage: python scripts/test_modules.py   (exit 1 on any failure)
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
MODS = SKILLS / "2d-pack-index" / "modules"
CORE = ["2d-code-hygiene", "2d-game-feel", "2d-ui-touch-mobile", "2d-performance-android", "2d-save-systems", "2d-art-pipeline", "2d-level-pacing-prototype"]
OPTIONAL = ["2d-camera", "2d-audio", "2d-shaders", "2d-physics-tuning", "2d-ai-pathing", "2d-procedural"]
GENRE = ["genre-puzzle", "genre-platformer", "genre-tower-defense", "genre-roguelike", "genre-card"]
fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {str(detail)[:300]}"))
    if not ok:
        fails.append(name)


def front(path):
    t = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.match(r"---\n(.*?)\n---\n", t, re.S)
    return dict(re.findall(r"^(\w+):\s*(.+)$", m.group(1), re.M)) if m else None


for n in ["2d-pack-index"] + CORE:
    f = front(SKILLS / n / "SKILL.md") if (SKILLS / n / "SKILL.md").exists() else None
    check(f"skill {n}: frontmatter has name equal to the folder and a description", bool(f) and f.get("name") == n and bool(f.get("description")), f)

check("the 11 modules exist and are not skills", sorted(p.stem for p in MODS.glob("*.md")) == sorted(OPTIONAL + GENRE)
      and not any((SKILLS / m).exists() for m in OPTIONAL + GENRE))
check("modules carry no frontmatter (they are loaded by the index, not by Claude)", all(not p.read_text(encoding="utf-8").startswith("---") for p in MODS.glob("*.md")))
idx = (SKILLS / "2d-pack-index" / "SKILL.md").read_text(encoding="utf-8")
check("the index names every module", all(m in idx for m in OPTIONAL + GENRE))
check("the index reads gamekit.json, not a separate pack file", "gamekit.json" in idx and "2d-pack.json" not in idx)
tpl = json.loads((ROOT / "templates" / "project" / "gamekit.json").read_text(encoding="utf-8"))
check("gamekit.json template has an empty modules list", tpl.get("modules") == [], tpl)
check("game-setup asks for modules and records them", "2d-camera" in (SKILLS / "game-setup" / "SKILL.md").read_text(encoding="utf-8") and "`modules`" in (SKILLS / "game-setup" / "SKILL.md").read_text(encoding="utf-8"))
phys = (MODS / "2d-physics-tuning.md").read_text(encoding="utf-8")
check("physics module uses the current API names", "linearVelocity" in phys and "linear damping" in phys and "OverlapCircleNonAlloc" not in phys.replace("instead of the old `...NonAlloc` calls", ""), phys)
check("overlaps point at the kit's own skills", "/asset" in (SKILLS / "2d-art-pipeline" / "SKILL.md").read_text(encoding="utf-8") and "/build-android" in (SKILLS / "2d-performance-android" / "SKILL.md").read_text(encoding="utf-8"))
check("the performance skill dates its Play numbers", "2026-11-04" in (SKILLS / "2d-performance-android" / "SKILL.md").read_text(encoding="utf-8"))


def doctor(modules):
    with tempfile.TemporaryDirectory() as d:
        kit = dict(tpl, modules=modules)
        (Path(d) / "gamekit.json").write_text(json.dumps(kit), encoding="utf-8")
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "doctor.py"), "--root", d, "--json"], capture_output=True, text=True)
        rows = json.loads(r.stdout) if r.stdout.strip().startswith("[") else []
        return next((x for x in rows if x["id"] == "modules"), None), r


def doctor_orientation(value):
    with tempfile.TemporaryDirectory() as d:
        kit = dict(tpl, orientation=value) if value is not None else {k: v for k, v in tpl.items() if k != "orientation"}
        (Path(d) / "gamekit.json").write_text(json.dumps(kit), encoding="utf-8")
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "doctor.py"), "--root", d, "--json"], capture_output=True, text=True)
        rows = json.loads(r.stdout) if r.stdout.strip().startswith("[") else []
        return next((x for x in rows if x["id"] == "orientation"), None)


for val, want in (("portrait", "ok"), ("landscape", "ok"), (None, "ok"), ("sideways", "warn"), ("Landscape", "warn")):
    row = doctor_orientation(val)
    check(f"doctor: orientation {val!r} is {want}", bool(row) and row["status"] == want, row)

row, r = doctor(["2d-camera", "genre-puzzle"])
check("doctor: valid modules are ok", bool(row) and row["status"] == "ok", (row, r.stderr))
row, r = doctor(["2d-camera", "nope"])
check("doctor: an unknown module is a warning", bool(row) and row["status"] == "warn" and "nope" in row["detail"], row)
row, r = doctor(["genre-puzzle", "genre-card"])
check("doctor: two genres is a warning", bool(row) and row["status"] == "warn" and "genre" in row["detail"], row)
row, r = doctor([])
check("doctor: no modules means core only", bool(row) and row["status"] == "ok" and "core only" in row["detail"], row)

# ---- R24 U-01: apply_template.py refuses bad --id / --env / --name before writing anything ----
APPLY = ROOT / "scripts" / "apply_template.py"


def apply(root, *args):
    return subprocess.run([sys.executable, str(APPLY), "--root", str(root), "--name", "My Game", *args], capture_output=True, text=True)


def all_files(folder):
    return [p for p in Path(folder).rglob("*") if p.is_file()]


with tempfile.TemporaryDirectory() as d:
    outer = Path(d)
    game = outer / "a" / "b" / "game"
    game.mkdir(parents=True)
    bad_args = [("--id", "../../../../ESCAPED"), ("--id", "a/b"), ("--id", "a" + chr(92) + "b"), ("--id", 'My"Game'), ("--id", "1Game"),
                ("--id", "class"), ("--id", "CON"), ("--id", "com1"), ("--id", "Ok Game"), ("--id", ""), ("--id", "G" * 65),
                ("--env", 'X"; rm'), ("--env", "../e"), ("--env", "lower"), ("--env", "1ABC")]
    for flag, val in bad_args:
        r = apply(game, flag, val)
        check(f"apply_template: {flag} {val!r} is refused with exit 2 and writes nothing", r.returncode == 2 and not all_files(outer), (r.returncode, r.stderr[-200:], all_files(outer)[:3]))
    for bad_name in ['My "Game"', "My" + chr(92) + "Game", "My\nGame", "   "]:
        r = subprocess.run([sys.executable, str(APPLY), "--root", str(game), "--name", bad_name], capture_output=True, text=True)
        check(f"apply_template: --name {bad_name!r} is refused with exit 2 and writes nothing", r.returncode == 2 and not all_files(outer), (r.returncode, r.stderr[-200:]))
    r = subprocess.run([sys.executable, str(APPLY), "--root", str(game), "--name", "Class"], capture_output=True, text=True)
    check("apply_template: a name whose default id is fine (Class -> Class) still works", r.returncode == 0, r.stderr[-200:])

with tempfile.TemporaryDirectory() as d:
    game = Path(d) / "game"
    game.mkdir()
    r = apply(game, "--id", "SkyRook", "--env", "SKY_ROOK")
    files = all_files(game)
    outside = [p for p in all_files(d) if game not in p.parents]
    check("apply_template: a valid id writes the kit inside the root only", r.returncode == 0 and len(files) > 10 and not outside, (r.returncode, r.stderr[-200:], outside[:3]))
    check("apply_template: the id becomes the Assets folder and no token is left", (game / "Unity" / "Assets" / "SkyRook" / "Editor").is_dir()
          and not any("__" in str(p.relative_to(game)) for p in files)
          and not [p for p in files if "__ID__" in p.read_text(encoding="utf-8", errors="ignore") or "__NAME__" in p.read_text(encoding="utf-8", errors="ignore")])
    broken = []
    for p in files:
        try:
            if p.suffix == ".json":
                json.loads(p.read_text(encoding="utf-8"))
            elif p.suffix == ".py":
                compile(p.read_text(encoding="utf-8"), str(p), "exec")
            elif p.suffix == ".cs":
                s = p.read_text(encoding="utf-8")
                assert s.count("{") == s.count("}"), "unbalanced braces"
        except Exception as e:  # noqa: BLE001
            broken.append((p.name, repr(e)[:80]))
    check("apply_template: json, python and C# braces of the filled templates parse", not broken, broken)
    cs = (game / "Unity" / "Assets" / "SkyRook" / "Editor" / "AutomationAndroid.cs").read_text(encoding="utf-8")
    check("apply_template: env prefix reaches the keystore variable names", '"SKY_ROOK_KEYSTORE"' in cs)

# ---- R24 U-02: config paths must stay inside the game root ----
import shutil

AUTO = ROOT / "templates" / "automation"


def make_game(base, **cfg):
    """A throwaway game folder with the kit's automation/ copied in and the given config values changed."""
    game = Path(base) / "game"
    shutil.copytree(AUTO, game / "automation")
    c = json.loads((AUTO / "config.json").read_text(encoding="utf-8"))
    c.update(cfg.pop("config", {}))
    (game / "automation" / "config.json").write_text(json.dumps(c), encoding="utf-8")
    if "target" in cfg:
        t = json.loads((AUTO / "asset-types.json").read_text(encoding="utf-8"))
        t["background"]["target"] = cfg["target"]
        (game / "automation" / "asset-types.json").write_text(json.dumps(t), encoding="utf-8")
    return game


def common_call(game, code):
    return subprocess.run([sys.executable, "-c", f"import sys; sys.path.insert(0, r'{game / 'automation' / 'scripts'}'); import common; {code}"],
                          capture_output=True, text=True)


def u02_case(label, outside_ok, **cfg):
    with tempfile.TemporaryDirectory() as d:
        outside = Path(d) / "OUTSIDE"
        cfg_vals = {k: (v.replace("{OUT}", str(outside)) if isinstance(v, str) else v) for k, v in cfg.get("config", {}).items()}
        target = cfg.get("target", "Assets/bg_{name}.png").replace("{OUT}", str(outside).replace(chr(92), "/"))
        game = make_game(d, config=cfg_vals, target=target)
        r = common_call(game, "print(common.review_dir()); print(common.asset_target(common.load_asset_types()['background'], 'x'))")
        refused = r.returncode != 0 and "outside" in r.stderr
        check(f"config path {label}: {'accepted' if outside_ok else 'refused'}", (not refused and r.returncode == 0) if outside_ok else refused, (r.returncode, r.stderr[-200:]))


u02_case("default config", True)
u02_case("unityProject '.' (project at the repo root)", True, config={"unityProject": "."})
u02_case("a nested target folder", True, target="Assets/Deep/er/bg_{name}.png")
u02_case("absolute unityProject", False, config={"unityProject": "{OUT}"})
u02_case("unityProject with ..", False, config={"unityProject": "../OUTSIDE"})
u02_case("absolute reviewDir", False, config={"reviewDir": "{OUT}"})
u02_case("reviewDir with ..", False, config={"reviewDir": "../OUTSIDE"})
u02_case("asset target with ../..", False, target="../../OUTSIDE/bg_{name}.png")
u02_case("asset target that leaves the Unity project but stays in the repo", False, target="../automation/bg_{name}.png")
u02_case("absolute asset target", False, target="{OUT}/bg_{name}.png")

ps = shutil.which("powershell") or shutil.which("pwsh")
if ps:
    for label, val, ok in (("unityProject '.'", ".", True), ("absolute unityProject", "C:/Windows", False), ("unityProject with ..", "../x", False)):
        with tempfile.TemporaryDirectory() as d:
            game = make_game(d, config={"unityProject": val})
            r = subprocess.run([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(game / "automation" / "scripts" / "run_unity.ps1"), "-Method", "Tests"],
                               capture_output=True, text=True, timeout=60)
            refused = "points outside the game folder" in (r.stdout + r.stderr)
            check(f"run_unity.ps1: {label} {'passes the root check' if ok else 'is refused before Unity or any log is touched'}",
                  (not refused) if ok else (refused and r.returncode != 0 and not (game / "automation" / "logs").exists()), (r.returncode, (r.stdout + r.stderr)[-200:]))
    for script, ok_val_expect in (("install_apk.ps1", "No APK"),):
        for label, val, ok in (("unityProject '.'", ".", True), ("absolute unityProject", "C:/Windows", False), ("unityProject with ..", "../x", False)):
            with tempfile.TemporaryDirectory() as d:
                game = make_game(d, config={"unityProject": val})
                r = subprocess.run([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(game / "automation" / "scripts" / script)],
                                   capture_output=True, text=True, timeout=60)
                out = r.stdout + r.stderr
                refused = "points outside the game folder" in out
                check(f"{script}: {label} {'passes the root check' if ok else 'is refused'}", (not refused and ok_val_expect in out) if ok else (refused and r.returncode != 0), (r.returncode, out[-200:]))
    for label, val in (("absolute unityProject", "C:/Windows"), ("unityProject with ..", "../x")):
        with tempfile.TemporaryDirectory() as d:
            game = make_game(d, config={"unityProject": val})
            r = subprocess.run([ps, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(game / "automation" / "scripts" / "nightly.ps1")],
                               capture_output=True, text=True, timeout=60)
            out = r.stdout + r.stderr
            check(f"nightly.ps1: {label} is refused before Unity is started", "points outside the game folder" in out and r.returncode == 1 and not (game / "automation" / "logs").exists(), (r.returncode, out[-200:]))
else:
    print("SKIP run_unity.ps1, install_apk.ps1, nightly.ps1 root check (no powershell on PATH)")

# ---- R24 U-03: finalize_asset.py --preview (old name --dry-run) writes only the review preview ----
try:
    from PIL import Image
except ImportError:
    Image = None
    print("SKIP finalize_asset tests (Pillow is not installed)")


def finalize(game, *args):
    Image.new("RGB", (64, 64), (200, 200, 200)).save(game / "pick.png")
    return subprocess.run([sys.executable, str(game / "automation" / "scripts" / "finalize_asset.py"), "--type", "background", "--name", "x",
                           "--pick", str(game / "pick.png"), *args], capture_output=True, text=True, cwd=game, timeout=60)


def written(game):
    skip = {"automation", "pick.png"}
    return sorted(p.relative_to(game).as_posix() for p in game.rglob("*") if p.is_file() and p.relative_to(game).parts[0] not in skip)


if Image:
    for flag in ("--preview", "--dry-run"):
        with tempfile.TemporaryDirectory() as d:
            game = make_game(d)
            r = finalize(game, flag)
            check(f"finalize_asset {flag}: writes only ArtReview/background_x/final.png", r.returncode == 0 and written(game) == ["ArtReview/background_x/final.png"], (r.returncode, r.stderr[-200:], written(game)))
            check(f"finalize_asset {flag}: note about the old name only for --dry-run", ("--preview" in r.stderr) == (flag == "--dry-run"), r.stderr[-200:])
    with tempfile.TemporaryDirectory() as d:
        game = make_game(d, target="Assets/bg_{name}.png")
        r = finalize(game)
        check("finalize_asset (no flag): writes final.png, the Unity file and approved.json", r.returncode == 0 and written(game) == [
            "ArtReview/background_x/approved.json", "ArtReview/background_x/final.png", "Unity/Assets/bg_x.png"], (r.returncode, r.stderr[-200:], written(game)))
    with tempfile.TemporaryDirectory() as d:
        game = make_game(d, target="../../OUTSIDE/bg_{name}.png")
        r = finalize(game)
        check("finalize_asset: a target outside the Unity project fails before creating any folder", r.returncode != 0 and "outside" in r.stderr
              and not (game / "ArtReview").exists() and not (Path(d) / "OUTSIDE").exists(), (r.returncode, r.stderr[-200:], written(game)))

# ---- R24 orientation: the C# template honours gamekit.json (static check only; the C# is not compiled here) ----
cs_text = (ROOT / "templates" / "Unity" / "Assets" / "__ID__" / "Editor" / "AutomationAndroid.cs").read_text(encoding="utf-8")
check("orientation (static): the C# no longer forces Portrait", "defaultInterfaceOrientation = UIOrientation.Portrait" not in cs_text and "defaultInterfaceOrientation = LoadOrientation()" in cs_text)
check("orientation (static): it reads gamekit.json and maps landscape to LandscapeLeft, portrait to Portrait",
      '"gamekit.json"' in cs_text and 'case "landscape": return UIOrientation.LandscapeLeft;' in cs_text and 'case "portrait": return UIOrientation.Portrait;' in cs_text)
check("orientation (static): anything else warns and falls back to portrait", "is not portrait or landscape; using portrait" in cs_text)
check("orientation: the gamekit.json template default is a value the C# accepts", tpl.get("orientation") in ("portrait", "landscape"), tpl.get("orientation"))

# ---- game root: the C# finds gamekit.json instead of assuming the Unity project is in Unity/ (static check; not compiled here) ----
ed = ROOT / "templates" / "Unity" / "Assets" / "__ID__" / "Editor"
cs_all = {f.name: f.read_text(encoding="utf-8") for f in ed.rglob("*.cs")}
bad = [n for n, t in cs_all.items() if 'ProjectRoot, ".."' in t or '"..", ".."' in t]
check("game root (static): no C# path assumes the Unity project sits one folder below the game root", not bad, bad)
check("game root (static): Automation and Checks both look for gamekit.json upward from the Unity project",
      all('GameRoot' in cs_all[n] and 'Path.Combine(dir.FullName, "gamekit.json")' in cs_all[n] for n in ("AutomationCommands.cs", "Checks.cs")))
check("game root (static): reports, gamekit.json, config.json and Builds all hang off GameRoot",
      'Path.Combine(GameRoot, "automation", "reports")' in cs_all["Checks.cs"] and cs_all["AutomationAndroid.cs"].count("Path.Combine(GameRoot, ") == 3)

print(f"\n{len(fails)} failure(s)")
sys.exit(1 if fails else 0)
