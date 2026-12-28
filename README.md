![unity-game-kit: the same Unity setup every time, and it tells you what is missing](assets/readme-banner.png)

# unity-game-kit

The same Unity setup every time, and it tells you what is missing.

Made by [Byterive](https://byterive.com).

NetSuite and integration studio. We connect business systems and share our tools.

Version 0.3.2 · MIT · Works with Claude Code

## What it does

We built unity-game-kit to set up a Unity game project the same way every time, then check what is still missing. It adds:

- Editor build and check scripts
- an Android build and install pipeline
- a local ComfyUI art pipeline with model comparison
- seven 2D game skills with optional modules
- a doctor that names the next missing step

Scope: Windows, Unity 6, Android.

## How it works

![How Unity Game Kit works: game setup, game doctor, art asset, check, build Android](assets/workflow.png)

1. `/game-setup` copies the kit into the project.
2. `/game-doctor` finds the next missing step.
3. `/asset` makes art with your local ComfyUI.
4. `/check` runs compile and test checks, and takes a play-mode screenshot when the Editor is open.
5. `/build-android` builds an APK or a signed AAB.

## Install

```
/plugin marketplace add Byterive/kit
/plugin install unity-game-kit@byterive-kit
```

Pick **project** scope inside each game. After a new version is released: `/plugin marketplace update byterive-kit`.

## Try it

1. `/game-setup`
   It asks the game name, platforms, orientation, art style and 2D modules, copies the kit, and runs the doctor.
2. `/game-doctor`
   It checks the real project and prints a table with the next missing step.
3. `/check`
   It runs the compile and test checks and reports pass or fail. The level check runs only if the game has one and its data or logic changed; the play-mode screenshot needs the Editor open.

![Example /game-doctor output on a new project: a table of checks marked OK, WARN or MISSING, and the next step, git init](assets/game-doctor.png)

## What you get

| skill | what it does | result |
|---|---|---|
| `/game-setup` | Asks name, platforms, orientation, art style and 2D modules; copies the kit; runs the doctor | Editor scripts, `automation/`, `gamekit.json`, `.gitignore` lines; existing files are never overwritten |
| `/game-doctor` | Checks the real project: Unity modules, packages, kit scripts, scene, tests, Unity CLI, Python, ComfyUI, Android settings | a table and the next missing step |
| `/check` | Compile errors and tests; level check if the game has one and its data or logic changed; play-mode screenshot with the Editor open | pass or fail, plus a screenshot when the Editor is open |
| `/content-check` | Runs the game's own validator, if it has one | problems found, or clean |
| `/asset` | Art brief, ComfyUI options, you pick, iterate, the approved asset goes into the project | a placed asset |
| `/art-compare` | Checkpoint, LoRA and strength grid on one fixed prompt | labelled grids and a pick |
| `/build-android` | Development APK over USB, or a signed AAB for Google Play | an installed build or a bundle |
| `/store-shots` | Captures and frames store screenshots | store-ready images |

## Commands

Type the command, then say what you want in plain words. The commands define no flags of their own; the flags listed belong to the scripts they run.

### /game-setup
- **When:** a new or existing Unity game, or to fill gaps after an earlier run.
- **Arguments:** none. Script `apply_template.py`: `--root`, `--name`, `--id`, `--env`, `--dry-run`.
- **Writes:** Editor scripts, `automation/`, `gamekit.json`, `.gitignore` lines and a `CLAUDE.md` section. It can run `git init` and commits in small steps. If the kickoff plugin is installed it also runs `/kickoff:kickoff`.
- **Asks first:** name, platforms, orientation, art and 2D modules; shows what will be written before writing; asks before changing anything you wrote. Existing files are not overwritten.
- **Example:** `/game-setup`, then "name it Gem Quest, landscape, no modules".

### /game-doctor
- **When:** to see what is missing, or after you fixed something.
- **Arguments:** none. Script `doctor.py`: `--root`, `--json`, `--brief`, `--write-status` (the command uses this one).
- **Writes:** the Setup section of `PROJECT_STATUS.md` (creating the file if needed), and your skips and notes in `gamekit.json`. It prints install hints and installs nothing.
- **Asks first:** about checks it cannot read; it takes you through one fix at a time.
- **Example:** `/game-doctor`, then "skip ComfyUI".

### /check
- **When:** after a change, before you call it done.
- **Arguments:** none. With the Editor closed it uses `run_unity.ps1 -Method Tests`.
- **Writes:** reports, logs and screenshots under `automation/`; it fixes compile errors and failures it finds in your code. The play-mode screenshot needs the Editor open, and the content check runs only if the game has one and its data or logic changed.
- **Asks first:** to click the menu items if the Unity CLI is not connected.
- **Example:** `/check`

### /content-check
- **When:** after changing levels, data or game logic, and before a build.
- **Arguments:** none. It runs the method named in `contentCheckMethod` in `automation/config.json`.
- **Writes:** a report in `automation/reports/`. With no validator set, it offers to write one.
- **Asks first:** before writing a validator or changing game data.
- **Example:** `/content-check`

### /asset
- **When:** you want new art or a change to a sprite, background or icon. ComfyUI must be running.
- **Arguments:** none. Script `comfy_run.py`: `--type`, `--name`, `--subject`, `--prompt`, `--negative`, `--count`, `--seed`, `--source`, `--denoise`. Script `finalize_asset.py`: `--type`, `--name`, `--pick`, `--preview`.
- **Writes:** briefs and options in `ArtReview/`. After you name the final option: a git branch, the PNG in the Unity project (the old one is backed up), any code needed to load it, and a commit.
- **Asks first:** which option is final; and before continuing if git has other uncommitted work.
- **Example:** `/asset a red gem with a star symbol`

### /art-compare
- **When:** you want to choose a checkpoint, LoRA or strength.
- **Arguments:** none. Script `compare_models.py`: a matrix file, `--dry-run`.
- **Writes:** matrix files in `automation/compare/`, images and grids in `ArtReview/compare/`, missing entries in `automation/model-settings.json`. After you pick: `automation/config.json`, `automation/art-bible.md` and a commit.
- **Asks first:** your pick after each round, and before a run of more than about 60 images.
- **Example:** `/art-compare all SDXL checkpoints on a gem icon`

### /build-android
- **When:** to try the game on your phone, or to make a Google Play bundle.
- **Arguments:** none. Script `run_unity.ps1`: `-Method BuildAndroid` or `BuildAndroidRelease`, `-Extra`. Script `install_apk.ps1`: `-Apk`.
- **Writes:** runs `/check` first, applies the Android Player Settings, writes to `Builds/Android/`, then installs and starts the development APK on a connected phone.
- **Asks first:** a release bundle is built only when you ask; it needs a package id and keystore environment variables, and asks you to raise `versionCode`. Passwords are not written to files.
- **Example:** `/build-android`

### /store-shots
- **When:** you need store screenshots.
- **Arguments:** none.
- **Writes:** captures in `automation/reports/screenshots/`, a framing script in `automation/scripts/`, finished images in `StoreAssets/<date>/`. The Editor must be open.
- **Asks first:** which 4 to 6 moments to capture.
- **Example:** `/store-shots`

## The 2D skills

Seven are always on: `2d-code-hygiene`, `2d-game-feel`, `2d-ui-touch-mobile`, `2d-performance-android`, `2d-save-systems`, `2d-art-pipeline` and `2d-level-pacing-prototype`.

`2d-pack-index` loads the optional modules a game lists in `gamekit.json`: camera, audio, shaders, physics tuning, AI pathing, procedural, and at most one genre.

- `2d-code-hygiene`: C# gameplay habits, ScriptableObject data, seeded random numbers, no per-frame allocations.
- `2d-game-feel`: feedback on events, hit-stop, camera shake and easing, with reduce-motion settings.
- `2d-ui-touch-mobile`: touch UI, safe areas, touch target sizes and input.
- `2d-performance-android`: profiling on a device and Android release rules.
- `2d-save-systems`: versioned saves, migrations, atomic writes and backups.
- `2d-art-pipeline`: checks before and during sprite, icon and tile import.
- `2d-level-pacing-prototype`: difficulty pacing, quick prototypes and scope.
- `2d-pack-index`: loads only the optional modules the game turned on.

The Google Play figures in the 2D pack are dated 2026-11-04; the 16 KB and 64-bit lines, and the screenshot limits in `/store-shots`, were checked 2026-12-09. Check them before you release.

## What runs on your machine

On session start, a hook runs `scripts/doctor.py --brief` (Python standard library only). In a project with a `gamekit.json` it reads your project files, checks whether ComfyUI answers at the address below, and prints one line if setup items need attention. Outside a kit project it stays silent.

The doctor prints install hints as text. It never runs them for you.

More in the [how-to](https://github.com/Byterive/kit/blob/main/docs/howto/02-unity-game-kit.md).

## Needs and limits

- Windows, Unity 6, Python 3, and an Android phone for builds.
- Art generation needs a local ComfyUI and models you download yourself under their own licences. `reference/comfyui-models.md` lists models for a 12 GB GPU and has a licences section.
- ComfyUI is expected on your own machine: `comfyUrl` in `automation/config.json` is `http://127.0.0.1:8188` by default. The kit uses whatever address is set there, so a different address receives what the kit sends: your prompts, generation settings and any image you iterate on.
- Background removal uses `rembg` and `onnxruntime`. You install them yourself with pip (`pip install -r automation/requirements.txt`); the kit does not bundle or auto-install them.
- Privacy: see [PRIVACY.md](PRIVACY.md).

## Tests

```
python scripts/test_modules.py
```

## Support

Ask a question or report a problem on the [issues page](https://github.com/Byterive/unity-game-kit/issues). Don't put private data in a public issue.

## Licence

License: MIT. Copyright (c) 2026 Junaid Iqbal (Byterive).

Unity, ComfyUI, Android, Google Play and NetSuite are trademarks of their owners; this project is not affiliated with them.

*Independent project by Byterive. Not affiliated with or endorsed by Anthropic.* · [byterive.com](https://byterive.com)
