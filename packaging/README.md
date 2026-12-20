# Installing from the pacman repository

The repository serves x86_64 packages built in Arch Linux. The niri 26.04 builds for libdisplay-info 0.4 require the `libdisplay-info.so=4-64` provider. On CachyOS, the package also needs a compatible set of system libraries. Keep the stock Niri login option available until you have tested the VMware session.

1. Download the [public signing key](https://raw.githubusercontent.com/AlikNT/niri-vmware/v1.1.0/packaging/niri-vmware.asc). Verify the complete primary fingerprint before trusting it.

   ```bash
   gpg --show-keys --with-fingerprint niri-vmware.asc
   ```

   The primary fingerprint is `BD91 2C5B 6099 1C95 6173 B411 7BE0 0280 A730 FACD`.

2. Add the key to pacman and trust it locally.

   ```bash
   sudo pacman-key --add niri-vmware.asc
   sudo pacman-key --lsign-key BD912C5B60991C956173B4117BE00280A730FACD
   ```

3. Append the contents of [pacman.conf](pacman.conf) to `/etc/pacman.conf`. Install with a full system upgrade.

   ```bash
   sudo pacman -Syu niri-vmware
   niri-vmware-doctor
   ```

   If the transaction cannot resolve the required library ABI, use the [local build instructions](../README.md#local-build) for your current distribution. Check diagnostics before logging out.

Both the repository database and package must pass signature verification. The [pacman release](https://github.com/AlikNT/niri-vmware/releases/tag/pacman) retains each binary package and its corresponding source archive with vendored Rust dependencies. The release also includes signatures for both files.

## Maintaining the repository

The GitHub workflow checks Arch package versions every six hours and rebuilds when the source recipe or tracked libraries change. It stops if the Arch niri version differs from the version in the recipe. A manual run builds on demand. Set the **publish** input to publish a successful build.

The `pacman` GitHub environment contains a signing subkey restricted to the main branch. Renew the signing subkey before its expiry on December 19, 2028. Keep the primary key and revocation certificate backed up privately. The build job has no access to the signing key.

The workflow uploads versioned assets before replacing the signed indices. A refresh during replacement can fail temporarily. Run the same full upgrade again once the workflow finishes. If publishing is interrupted during replacement, restore the previous index and signature together from the release's staged assets before starting another publish.
