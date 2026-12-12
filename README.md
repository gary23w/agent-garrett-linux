# Agent Garrett Linux repositories

Install [Agent Garrett](https://github.com/gary23w/agent-garrett) through the publisher’s signed repositories. These repositories serve x86-64 and ARM64 desktops with glibc 2.35 or newer, OpenGL and X11 or XWayland. Hosted AI requires an active Agent Garrett plan.

## Install

Pick one method. Run the commands in a fresh directory. The APT and RPM commands check the configuration file digest before enabling a repository. Adding the repository lets your system package manager find future published releases.

The [Linux release key](https://gary23w.github.io/agent-garrett-linux/agent-garrett-linux.asc) has fingerprint `E6A2 1C1C F0EB AA4E 35ED 1F69 12B6 DBA0 30A6 9177`. Check that fingerprint against the [release](https://github.com/gary23w/agent-garrett/releases/tag/v1.1.51) before approving a key import. The APT source embeds this key for this repository only. RPM systems may ask to trust this key for metadata and packages separately.

### Ubuntu, Mint and Debian

Requires APT 2.4 or newer. The package is named `agent-garrett`.

```sh
curl -fLsS https://gary23w.github.io/agent-garrett-linux/agent-garrett.sources -o agent-garrett.sources &&
echo '27d36c04631d556760a220de5bd76ef31e19a2b096bf1085a1750a34ebc57cc9  agent-garrett.sources' | sha256sum -c - &&
sudo install -m 0644 agent-garrett.sources /etc/apt/sources.list.d/agent-garrett.sources &&
sudo apt update &&
sudo apt install agent-garrett
```

### Fedora

```sh
curl -fLsS https://gary23w.github.io/agent-garrett-linux/agent-garrett.repo -o agent-garrett.repo &&
echo '3dc1c4cba3eb52cd245f98939cc73d65cff21790838c4c12763f2efd0fdbb563  agent-garrett.repo' | sha256sum -c - &&
sudo install -m 0644 agent-garrett.repo /etc/yum.repos.d/agent-garrett.repo &&
sudo dnf install agent-garrett
```

### openSUSE Tumbleweed

```sh
curl -fLsS https://gary23w.github.io/agent-garrett-linux/agent-garrett.repo -o agent-garrett.repo &&
echo '3dc1c4cba3eb52cd245f98939cc73d65cff21790838c4c12763f2efd0fdbb563  agent-garrett.repo' | sha256sum -c - &&
sudo install -m 0644 agent-garrett.repo /etc/zypp/repos.d/agent-garrett.repo &&
sudo zypper refresh agent-garrett &&
sudo zypper install agent-garrett
```

### Flatpak

To find Agent Garrett in a Flatpak-enabled software center, add the [publisher’s repository](https://gary23w.github.io/agent-garrett-linux/agent-garrett.flatpakrepo) and refresh its catalog. Search for **Agent Garrett**. This catalog is separate from Flathub. You can check it in a terminal.

```sh
flatpak remote-add --user --if-not-exists agent-garrett https://gary23w.github.io/agent-garrett-linux/agent-garrett.flatpakrepo
flatpak update --user --appstream agent-garrett
flatpak search --user "Agent Garrett"
```

Open the [Agent Garrett install reference](https://gary23w.github.io/agent-garrett-linux/agent-garrett.flatpakref) with your software center. On a system with Flatpak, you can also install it from a terminal.

```sh
flatpak install --user --from https://gary23w.github.io/agent-garrett-linux/agent-garrett.flatpakref
flatpak run io.github.gary23w.AgentGarrett
```

The reference adds the publisher’s signing key for the app and points to Flathub for the Freedesktop runtime. The app has a separate profile and limited access to local files. Use `flatpak update --user io.github.gary23w.AgentGarrett` to update. If you installed a standalone bundle, back up your profile and close the app before switching. Use `flatpak uninstall --user io.github.gary23w.AgentGarrett` without deleting the application data, then install the reference.

### Arch Linux

The signed pacman repository uses the same package name as the downloadable Arch package. Use this method if you trust this publisher as a package signer on your machine. The local signature adds that trust to your pacman keyring. For a single download without adding a repository, see [the download page](https://gary23w.github.io/agent-garrett/#linux).

Verify the public key and fingerprint before adding it.

```sh
curl -fLsS https://gary23w.github.io/agent-garrett-linux/agent-garrett-linux.asc -o agent-garrett-linux.asc &&
echo '526d046a6a3aeaa0b941f50b76fa3112274544527edeb7a701f6b1054ad435c3  agent-garrett-linux.asc' | sha256sum -c - &&
gpg --show-keys --fingerprint agent-garrett-linux.asc
```

If the fingerprint matches the one above, use an initialized pacman keyring.

```sh
sudo pacman-key --add agent-garrett-linux.asc &&
sudo pacman-key --lsign-key E6A21C1CF0EBAA4E35ED1F6912B6DBA030A69177
```

Add the following section once to `/etc/pacman.conf`. Leave `$arch` as written.

```ini
[agent-garrett]
SigLevel = Required
Server = https://gary23w.github.io/agent-garrett-linux/arch/$arch
```

Refresh the system and install the package. This command also upgrades other Arch packages.

```sh
sudo pacman -Syu agent-garrett/agent-garrett-bin
```

Remove the package with `sudo pacman -R agent-garrett-bin`. Remove the section from `/etc/pacman.conf` if you stop using the repository.

## Run and update

Open Agent Garrett from your applications menu or type `agent-garrett`. Quit any other copy first. Native packages, Homebrew and AppImage use `~/.local/share/garrett/data` by default. Back it up before switching. A Flatpak or Snap uses its own profile.

Use the same package manager for updates and removal. Removing the package preserves your profile. To stop receiving repository updates, also remove the configuration file you installed above. Other download methods are on the [downloads page](https://gary23w.github.io/agent-garrett/#linux).

## Releasing

The repository holds public keys, signed metadata and checksums. Keep pacman database and package signatures in binary form. Include a signed Flatpak summary and signed commits for both CPUs. The deployment job downloads packages from the desktop release and verifies them against `packages.sha256`. It has no signing credentials. To prepare a release, use an empty staging directory, update the build inputs, run `python3 build-indexes.py DIRECTORY_WITH_VERIFIED_PACKAGES` with dpkg and createrepo_c installed, and sign both indexes offline. Verify the signatures and clean installations before advertising a new release.
