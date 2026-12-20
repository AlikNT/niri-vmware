# Release notes

## v1.1.0 — 2026-12-20

- Publish signed x86_64 Arch builds, the pacman database, and corresponding source archives.
- Check for relevant library upgrades every six hours and publish successful rebuilds.

## Arch package 26.04-4

- Warn about missing shared libraries and symbols after pacman upgrades and removals.
- Check the installed binary before skipping a rebuild, even if the package version matches.
- Add `./doctor` and the installed `niri-vmware-doctor` command. Run diagnostics after installation via `./update`.

## Arch package 26.04-3

- Build niri 26.04 with system libdisplay-info 0.4 using the pinned Rust bindings from [niri #4916](https://github.com/niri-wm/niri/pull/4916). Retain the original locked dependencies on 0.3.

## v1.0.0 — 2026-12-20

First source release for niri 26.04 on x86-64 Arch Linux and CachyOS guests using VMware's vmwgfx driver. The Arch package version is `26.04-2`.

- Adds a separate **Niri (VMware)** login session alongside stock niri.
- Enables DRM cursor hotspot negotiation on vmwgfx and updates the active point when reusing cursor buffers.
- Includes a package validator, cursor plane sampler, interactive click test and local update command.

In one CachyOS VM the cursor plane was active in 60 of 60 samples with the patch and 0 of 60 with stock niri. The tester reported smooth motion. The interactive test covered one unrotated output at scale 1. Other output configurations still need real-session testing.

See [installation and rollback](README.md) and [licensing and changes](NOTICE.md).
