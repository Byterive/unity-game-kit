---
title: unity-game-kit privacy policy
summary: What unity-game-kit reads, writes and sends, how long data is kept, and how to contact us.
keywords: [unity-game-kit, privacy, data, policy]
status: confirmed
updated: 2026-12-29
---

# unity-game-kit privacy

This page says what unity-game-kit does with your data. It applies to unity-game-kit version 0.2 and later, until a newer version of this file replaces it. Date: 2026-12-29.

## What it reads
On session start, a hook runs `scripts/doctor.py --brief`, which uses only the Python standard library. In a project with a `gamekit.json` it reads your project files and checks whether ComfyUI answers at the address in `comfyUrl` in `automation/config.json` (default `http://127.0.0.1:8188`). It prints one line if setup items need attention, and stays silent in any other project.

The Android build reads your signing keystore path, alias and passwords from environment variables that you set in your own PowerShell window. The build guide says to keep passwords out of the project and out of git.

## What it writes and where
Assets go into your Unity project when you approve them; screenshots go into `automation/reports/screenshots/`. Setup copies the kit's Editor scripts, `automation/`, `gamekit.json` and `.gitignore` lines, and never overwrites an existing file. The doctor prints install hints as text and never runs them.

ComfyUI models and the pip packages `rembg` and `onnxruntime` are installed by you, not by the plugin.

## What it sends and to whom
Art generation sends your prompts, generation settings and any image you iterate on to the ComfyUI at the address in `automation/config.json`. With the default address (`http://127.0.0.1:8188`) that is your own computer, and this does not leave your machine. If you set a different address, that address receives it.

The nightly job, only if you run it with `-WithClaude` (off by default), has Claude Code read your test results and any new report in `automation/reports/` and write a summary there. Claude Code handles what it reads under its own terms.

## How long data is kept
Everything the plugin writes in your project folder stays there until you delete it. ComfyUI keeps its own copies of uploaded and generated images until you delete them there.

## Who it is for
We do not design unity-game-kit for people under 18, and we do not knowingly collect data from them.

## Other software
unity-game-kit runs inside Claude Code. Claude Code and the other tools it works with handle your data under their own terms. This page covers only unity-game-kit.

## Contact
Use the contact details on [byterive.com](https://byterive.com), or open an issue at [github.com/Byterive/unity-game-kit/issues](https://github.com/Byterive/unity-game-kit/issues) for questions and problem reports. Don't put private data in a public issue.

Unity, ComfyUI, Android and Google Play are trademarks of their owners; this project is not affiliated with them.

*Independent project by Byterive. Not affiliated with or endorsed by Anthropic.* · [byterive.com](https://byterive.com)
