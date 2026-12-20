# niri-vmware

[Русский](README.ru.md) · [Release notes](CHANGELOG.md) · [Licenses and credits](NOTICE.md)

An unofficial niri session for VMware guests where the pointer stutters under stock niri. It enables the dedicated DRM cursor plane on **vmwgfx** and keeps the stock **Niri** login option available for rollback.

niri-vmware targets niri 26.04 on x86_64 Arch Linux and CachyOS with systemd. The session was tested with SDDM. Both sessions use the same niri configuration.

## Build and install

### Signed package

Follow the [pacman repository setup](packaging/README.md) to verify and import the signing key and configure pacman. The packages are built on Arch Linux. CachyOS needs compatible system libraries. The [pacman release](https://github.com/AlikNT/niri-vmware/releases/tag/pacman) includes the packages, signatures and corresponding sources.

Once the repository is configured, install the package with a full system upgrade and check the installation before logging out.

```bash
sudo pacman -Syu niri-vmware
niri-vmware-doctor
```

Choose **Niri (VMware)** at the next login. If pacman cannot satisfy a library requirement, build locally against the libraries on your system.

### Local build

Install the prerequisites and clone the repository. Review the PKGBUILD and patches before running `./rebuild` as a regular user in a graphical session.

```bash
sudo pacman -S --needed base-devel clang rust niri python curl git
git clone https://github.com/AlikNT/niri-vmware.git
cd niri-vmware
./rebuild
./tools/check-package "$(makepkg --packagelist)"
sudo pacman -U "$(makepkg --packagelist)"
./doctor
```

An existing Rust toolchain with Cargo can also be used. The first build needs network access. The package depends on stock niri for shared resources, including `niri-shutdown.target`. The check validates the packaged files, service, launcher and your current config.

Save your work, log out when convenient and choose **Niri (VMware)** in SDDM. Do not start the service manually inside an existing graphical session.

### Building with libdisplay-info 0.4

For niri 26.04, package revision 26.04-3 selects the [bindings used by upstream niri](https://github.com/niri-wm/niri/pull/4916) when pkg-config detects libdisplay-info 0.4. Systems with 0.3 keep the original bindings. If the build reports `libdisplay-info < 0.4.0`, update the checkout with `git pull --ff-only` and repeat the build above. The v1.0.0 source archive predates this fix.

## Verify the cursor

Run the sampler once in each session. Move the pointer for three seconds during each run.

```bash
systemctl --user is-active niri-vmware.service
./tools/check-vmware-cursor
```

The service should be active only in the VMware session. The sampler uses Python and libdrm. It counts active cursor planes and reports hotspot coordinates. It cannot measure perceived smoothness. If the cursor stays on the primary plane, check `journalctl --user -b -u niri-vmware.service` and the `disable-cursor-plane` setting in the niri `debug` block.

For a fullscreen click test, install `gtk4`, `python-gobject` and `python-cairo`, then run `./tools/test-cursor` on a single unrotated output at scale 1. The test UI is in Russian. Pause before clicking each target, touch all four screen edges, and press Esc to exit. The first number pair measures distance from the target. **Δ DRM** compares GTK event coordinates with the plane origin plus hotspot. Movement during the click can produce a frame mismatch.

## Results on one CachyOS VM

| Session | Samples with a separate cursor plane |
| --- | ---: |
| Stock niri 26.04 | 0/60 |
| Niri (VMware) | 60/60 |

At 1918 × 920, 60 Hz and scale 1, the tester reported that stutter disappeared. Four clicks with arrow, text, link and resize cursors matched DRM coordinates within 0.5 px per axis. The tester confirmed correct shape changes and screen edges visually. The automatic edge counter did not register the contacts.

## Updates

Repository installations receive updates through `sudo pacman -Syu`. For a locally built package, run `./update` in the checkout (Python 3.11+) after a system update. If the installed version matches the target, the updater checks shared libraries and runs `--version` with immediate symbol binding. A failed check triggers a rebuild even at the same version. The updater builds in a temporary directory, validates the package, asks before invoking sudo and runs `./doctor` after installation. Use `--force` to rebuild unconditionally or `--no-install` to skip the install prompt. Use `./rebuild` for the pinned PKGBUILD.

### Before logging out

Starting with 26.04-4, a pacman hook checks the installed binary for missing libraries and unresolved symbols after package upgrades and removals. It only warns. It never builds, installs, reads your config or restarts the session. If a warning appears, stay logged in and run `niri-vmware-doctor`. Install a compatible repository update when available or rebuild locally with `./update`. Check again before signing out.

Run `./doctor` from the checkout or `niri-vmware-doctor` after installation. It checks package versions, linking, startup, config and session files. Service state, hook availability and vmwgfx detection are informational. A nonzero exit means a check failed. A config error needs a config fix. These checks cannot guarantee working graphics or smooth pointer motion.

The updater checks existing SHA256 pins. It computes new checksums from first downloads over HTTPS and updates the local recipe after successful validation. Review the changes before sharing them. If upstream adds hotspot support or a patch no longer applies, inspect the upstream changes before proceeding. Replaced files are backed up under `.build/previous-*/`.

## Repository maintenance

The [Arch repository workflow](https://github.com/AlikNT/niri-vmware/actions/workflows/pacman.yml) checks tracked Arch package versions every six hours and rebuilds when they change. A new upstream niri version, build failure or signing failure requires manual review. Enable [GitHub Actions failure notifications](https://docs.github.com/en/actions/concepts/workflows-and-actions/notifications-for-workflow-runs) on the account that configured the schedule.

To investigate, clone the repository and open the failed run on any development machine. Review the first error, update the recipe or patches as needed and run the workflow on `main` with `publish=false` for a build without publication. You can hand an agent the failed run URL and the checkout. The signing subkey is provided by GitHub Actions for publication. Test cursor changes in a VMware guest.

See the [repository maintenance notes](docs/obsidian/%D0%9E%D0%B1%D1%81%D0%BB%D1%83%D0%B6%D0%B8%D0%B2%D0%B0%D0%BD%D0%B8%D0%B5%20%D1%80%D0%B5%D0%BF%D0%BE%D0%B7%D0%B8%D1%82%D0%BE%D1%80%D0%B8%D1%8F%20niri-vmware.md) in Russian for dependency upgrades, failed releases and signing key renewal.

## Rollback

Choose **Niri** at login. To remove the extra session, run `sudo pacman -R niri-vmware` from the stock session. For a temporary software cursor, add `disable-cursor-plane` to the `debug` block. Remove it after testing because both sessions read that file.

## How it works

The [DRM cursor hotspot capability](https://docs.kernel.org/gpu/drm-uapi.html#drm-client-cap-cursor-plane-hotspot) lets virtual graphics drivers expose cursor planes to clients that supply the active point. The patches enable it after atomic modesetting on vmwgfx and compute the hotspot relative to the transformed cursor plane. If negotiation fails or either property is absent, the compositor can fall back to software rendering. See [Smithay issue 2012](https://github.com/Smithay/smithay/issues/2012).

Distributed under [GPL-3.0-or-later](LICENSE). Smithay code retains its [MIT notice](LICENSES/Smithay-MIT.txt).
