---
name: 2d-performance-android
description: Use when profiling or optimizing a 2D Unity game, or preparing an Android release build (IL2CPP, ARM64, AAB, keystore).
---

# 2D performance and Android release

## Performance
- Profile a development build on a real device; Editor numbers lie. Find the single biggest bottleneck (CPU vs GPU), fix it, re-measure.
- Budget 16.7 ms at 60 fps, 33 ms at 30 fps; leave thermal headroom.
- Pool frequently spawned objects (tiles, particles, popups). Avoid per-frame allocations.
- Sprite Atlases per screen to cut draw calls; ASTC textures on Android; watch texture memory; Read/Write off.
- Set `Application.targetFrameRate` deliberately with vSync off.
- Prefer algorithmic fixes over micro-optimizations; set asset budgets so gains hold.

## Android release
Building and signing is `/build-android` (APK for the phone, signed bundle for Play); this skill only keeps the rules in mind.
- Play requires the matching 64-bit version of every 32-bit native architecture you ship. Google's Unity steps for 64-bit are IL2CPP with ARM64 ticked (https://developer.android.com/google/play/requirements/64-bit). Ship an AAB, use an APK only for local tests.
- Play also sets a minimum target API level for new apps and updates. As of 2026-11-04 it is API 36 (Android 16) since 2026-08-31. It rises every year, so check the current number on Google's "Target API level requirements" page before a release.
- 16 KB page sizes (https://developer.android.com/guide/practices/page-sizes, read 2026-12-09): apps targeting Android 15 (API level 35) or higher must support 16 KB memory pages on 64-bit devices on Google Play, and from 2027-02-01 updates that do not cannot be released. This concerns native (NDK) libraries, including those from SDKs. Google's Unity guide says Unity 2021, 2022 and 6 support it but names no patch version, so check your editor version and plugins.
- Release minify/strip on; add `link.xml` if stripping breaks reflection.
- Keystore and passwords stay outside the repo; back them up. Never commit them.
- Launch the built output on a device before calling it done.
- Personal Play accounts created after 2023-11-13 must run a closed test with at least 12 testers opted in for 14 days before they can ask for production access. Check Play Console for the current rule.
