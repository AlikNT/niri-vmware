# Licensing and provenance

niri-vmware is an independent community modification. It is not affiliated with or endorsed by the niri, Smithay or VMware projects.

The original scripts, documentation, build recipe and modifications in this repository are distributed under the [GNU General Public License, version 3 or any later version](LICENSE) (SPDX `GPL-3.0-or-later`). The upstream material included in the patches retains its original notices and licenses.

| Upstream source | Authors | License |
| --- | --- | --- |
| [niri v26.04](https://github.com/niri-wm/niri/tree/v26.04) | Ivan Molodetskikh and niri contributors | [GPL-3.0-or-later](LICENSE) |
| [Smithay and smithay-drm-extras](https://github.com/Smithay/smithay/tree/ff5fa7df392cecfba049ffed55cdaa4e98a8e7ef) | Victor Berger, Victoria Brekenfeld, Bartłomiej Maryńczak and Smithay contributors | [MIT](LICENSES/Smithay-MIT.txt) |

## Changes made by the niri-vmware project on 2026-12-20

- `libdisplay-info-04.patch` adapts [niri PR 4916](https://github.com/niri-wm/niri/pull/4916) by Reilly Brogan and Ivan Molodetskikh to niri 26.04. It pins the [PolyMeilex bindings](https://github.com/PolyMeilex/libdisplay-info-rs/tree/a2890463af474e4ec3f0037d54d53caba2b9f38b) for libdisplay-info 0.4.
- `local-smithay.patch` changes the niri workspace and lockfile to build both Smithay dependencies from a local source tree.
- `niri-cursor.patch` passes the physical pointer position for named cursors and client-provided surfaces.
- `smithay-vmware.patch` changes DRM device initialization, plane selection, render elements, buffer reuse and atomic plane properties to support cursor hotspots on vmwgfx.
- `PKGBUILD` adapts niri's launcher, systemd user unit and desktop entry for a separate systemd session. The package uses the stock shutdown target.

This release contains a source build recipe and patches. The build downloads upstream sources and Cargo dependencies under their respective licenses. Anyone redistributing compiled packages must also address the applicable source distribution and third-party notice requirements.
