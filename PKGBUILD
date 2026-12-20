pkgname=niri-vmware
pkgver=26.04
pkgrel=5
pkgdesc="Separate niri session with vmwgfx cursor hotspot support"
arch=(x86_64)
url=https://github.com/AlikNT/niri-vmware
license=(GPL-3.0-or-later MIT)
# Reuse stock portals, shutdown target, IPC client and runtime dependencies.
depends=(niri bash libdisplay-info)
makedepends=(clang)
if [[ ${NIRI_LOCAL_RUST:-0} != 1 ]]; then
    makedepends+=(cargo)
fi
options=(!lto !debug)
_smithay=ff5fa7df392cecfba049ffed55cdaa4e98a8e7ef
source=("niri-$pkgver.tar.gz::https://codeload.github.com/niri-wm/niri/tar.gz/refs/tags/v$pkgver"
        "smithay-$_smithay.tar.gz::https://codeload.github.com/Smithay/smithay/tar.gz/$_smithay"
        local-smithay.patch niri-cursor.patch smithay-vmware.patch libdisplay-info-04.patch
        doctor 95-niri-vmware.hook)
sha256sums=('134c602d8e0d53413a52d6cd58f9ce7e79a07d03288ee0a51ba1abd5db1b1ad9'
            '2df0f01fd83ee01dc2fcd5976ac0004334b03ef567f467b6c511f11fc1c8a7b9'
            'e140a1ed1ee681f2659fd49252a9226584cabe2ca9d94860d58b0047b8f0ac1d'
            '9f04bc2ca7b31a34881f3c0fc3e46a4beac09b7a6663b20ecca95197812f259d'
            'e1ad368886e2d3c276e55c5b6d4244446fe42767ceaba2245e72cfc95def366f'
            '47de761745260a19e349e6086387e2f114ab1081037c58daac844d4d0f5838a9'
            '167a7346394ff9a21ffc52e48d8018ea2804911e48d6d7d8922a532c990a6ac7'
            '3f9a4c448a9a895b6d57b23bb1fb175f93351aba208e8a468bf499d2315ef8aa')

prepare() {
    ln -sfn "smithay-$_smithay" smithay
    patch -d smithay -Np1 --fuzz=0 < smithay-vmware.patch
    patch -d "niri-$pkgver" -Np1 --fuzz=0 < local-smithay.patch
    patch -d "niri-$pkgver" -Np1 --fuzz=0 < niri-cursor.patch

    # niri 26.04 pins bindings that reject libdisplay-info >= 0.4.
    # Follow niri PR 4916 for both niri and smithay-drm-extras.
    if pkg-config --atleast-version=0.4.0 libdisplay-info && [[ $pkgver == 26.04 ]]; then
        patch -d "niri-$pkgver" -Np1 --fuzz=0 < libdisplay-info-04.patch
    fi
}

build() {
    cd "niri-$pkgver"
    export NIRI_BUILD_COMMIT="vmware-$pkgrel"
    # Remap absolute paths in local crates without invalidating the registry cache.
    unset RUSTFLAGS
    export RUSTC_WRAPPER="$srcdir/remap-rustc"
    export NIRI_SOURCE_ROOT="$srcdir"
    cat > "$RUSTC_WRAPPER" <<'WRAPPER'
#!/bin/sh
exec "$@" --remap-path-prefix="$NIRI_SOURCE_ROOT=/usr/src/niri-vmware"
WRAPPER
    chmod +x "$RUSTC_WRAPPER"
    export CARGO_PROFILE_RELEASE_LTO=false CARGO_PROFILE_RELEASE_DEBUG=0 CARGO_PROFILE_RELEASE_OPT_LEVEL=2
    cargo build --locked --release --bin niri
}

check() {
    cd "niri-$pkgver"
    "${CARGO_TARGET_DIR:-target}/release/niri" validate -c resources/default-config.kdl
}

package() {
    install -Dm755 doctor "$pkgdir/usr/bin/niri-vmware-doctor"
    install -Dm644 95-niri-vmware.hook "$pkgdir/usr/share/libalpm/hooks/95-niri-vmware.hook"
    cd "niri-$pkgver"
    install -Dm755 "${CARGO_TARGET_DIR:-target}/release/niri" "$pkgdir/usr/bin/niri-vmware"
    install -Dm644 LICENSE "$pkgdir/usr/share/licenses/$pkgname/GPL-3.0.txt"
    install -Dm644 ../smithay/LICENSE.txt "$pkgdir/usr/share/licenses/$pkgname/Smithay-MIT.txt"
    cd resources
    install -Dm644 niri.service "$pkgdir/usr/lib/systemd/user/niri-vmware.service"
    sed -i 's|^ExecStart=.*|ExecStart=/usr/bin/niri-vmware --session|' "$pkgdir/usr/lib/systemd/user/niri-vmware.service"
    install -Dm644 niri.desktop "$pkgdir/usr/share/wayland-sessions/niri-vmware.desktop"
    sed -i 's/^Name=.*/Name=Niri (VMware)/;s/^Exec=.*/Exec=niri-vmware-session/' "$pkgdir/usr/share/wayland-sessions/niri-vmware.desktop"
    install -Dm755 niri-session "$pkgdir/usr/bin/niri-vmware-session"
    sed -i -e '/^elif hash dinitctl/,$d' \
        -e 's/exec niri --session/exec niri-vmware --session/' \
        -e 's/is-active niri.service/is-active niri.service niri-vmware.service/' \
        -e 's/start niri.service/start niri-vmware.service/' \
        "$pkgdir/usr/bin/niri-vmware-session"
    echo fi >> "$pkgdir/usr/bin/niri-vmware-session"
}
