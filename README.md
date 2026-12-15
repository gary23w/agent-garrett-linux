# Agent Garrett Linux repositories

Install [Agent Garrett](https://github.com/gary23w/agent-garrett) through the publisher’s signed repositories. These repositories serve x86-64 and ARM64 desktops with glibc 2.35 or newer, OpenGL and X11 or XWayland. Hosted AI requires an active Agent Garrett plan.

## Update an existing installation

The [signed repositories](https://linux.garrettstimpson.ca/) moved to **linux.garrettstimpson.ca** with version 1.1.57. If your package manager uses `gary23w.github.io/agent-garrett-linux`, switch once to receive 1.1.57 and later releases. Keep your current package format and profile. The signing key is unchanged.

- **Ubuntu, Mint and Debian** users can [replace the APT source](#ubuntu-mint-and-debian) using the same verified file and commands as a new install. Check the candidate with `apt-cache policy agent-garrett`.
- **Fedora and openSUSE** users can replace the repository file by following the [Fedora](#fedora) or [openSUSE](#opensuse-tumbleweed) steps below. Then run `sudo dnf upgrade --refresh agent-garrett` or `sudo zypper update agent-garrett`.
- **Arch Linux** users should replace the existing `Server` line under `[agent-garrett]` in `/etc/pacman.conf` with `Server = https://linux.garrettstimpson.ca/arch/$arch`. Keep `SigLevel = Required` and run `sudo pacman -Syu`.
- **Flatpak** users with the publisher’s existing user remote can keep their app and profile. Change the URL and update with the commands below. If you used a different remote name, check it with `flatpak remotes --user --show-details` and substitute that name.

```sh
flatpak remote-modify --user --url=https://linux.garrettstimpson.ca/flatpak/ agent-garrett
flatpak update --user --appstream agent-garrett
flatpak update --user io.github.gary23w.AgentGarrett
```

## Install

Pick one method. Run the commands in a fresh directory. The APT and RPM commands check the configuration file digest before enabling a repository. Adding the repository lets your system package manager find future published releases.

The [Linux release key](https://linux.garrettstimpson.ca/agent-garrett-linux.asc) has fingerprint `E6A2 1C1C F0EB AA4E 35ED 1F69 12B6 DBA0 30A6 9177`. Check that fingerprint against the [release](https://github.com/gary23w/agent-garrett/releases/latest) before approving a key import. The APT source embeds this key for this repository only. RPM systems may ask to trust this key for metadata and packages separately.

### Ubuntu, Mint and Debian

Requires APT 2.4 or newer. The package is named `agent-garrett`.

```sh
curl -fLsS https://linux.garrettstimpson.ca/agent-garrett.sources -o agent-garrett.sources &&
echo 'e4cfc1c5988ce1acdc252cb5fd43c4e789ed18e7509db850ab565607cd65a4ae  agent-garrett.sources' | sha256sum -c - &&
sudo install -m 0644 agent-garrett.sources /etc/apt/sources.list.d/agent-garrett.sources &&
sudo apt update &&
sudo apt install agent-garrett
```

### Fedora

```sh
curl -fLsS https://linux.garrettstimpson.ca/agent-garrett.repo -o agent-garrett.repo &&
echo 'fb2bfc957457b40dbdbbdda569d5a8dae5471f152f4c6e425f7610954d379ddb  agent-garrett.repo' | sha256sum -c - &&
sudo install -m 0644 agent-garrett.repo /etc/yum.repos.d/agent-garrett.repo &&
sudo dnf install agent-garrett
```

### openSUSE Tumbleweed

```sh
curl -fLsS https://linux.garrettstimpson.ca/agent-garrett.repo -o agent-garrett.repo &&
echo 'fb2bfc957457b40dbdbbdda569d5a8dae5471f152f4c6e425f7610954d379ddb  agent-garrett.repo' | sha256sum -c - &&
sudo install -m 0644 agent-garrett.repo /etc/zypp/repos.d/agent-garrett.repo &&
sudo zypper refresh agent-garrett &&
sudo zypper install agent-garrett
```

### Flatpak

To find Agent Garrett in a Flatpak-enabled software center, add the [publisher’s repository](https://linux.garrettstimpson.ca/agent-garrett.flatpakrepo) and refresh its catalog. Search for **Agent Garrett**. This catalog is separate from Flathub. You can check it in a terminal.

```sh
flatpak remote-add --user --if-not-exists agent-garrett https://linux.garrettstimpson.ca/agent-garrett.flatpakrepo
flatpak update --user --appstream agent-garrett
flatpak search --user Garrett
```

Open the [Agent Garrett install reference](https://linux.garrettstimpson.ca/agent-garrett.flatpakref) with your software center. On a system with Flatpak, you can also install it from a terminal.

```sh
flatpak install --user --from https://linux.garrettstimpson.ca/agent-garrett.flatpakref
flatpak run io.github.gary23w.AgentGarrett
```

The reference adds the publisher’s signing key for the app and points to Flathub for the Freedesktop runtime. The app has a separate profile and limited access to local files. Use `flatpak update --user io.github.gary23w.AgentGarrett` to update. If you installed a standalone bundle, back up your profile and close the app before switching. Use `flatpak uninstall --user io.github.gary23w.AgentGarrett` without deleting the application data, then install the reference.

### Arch Linux

The signed pacman repository uses the same package name as the downloadable Arch package. Use this method if you trust this publisher as a package signer on your machine. The local signature adds that trust to your pacman keyring. For a single download without adding a repository, see [the download page](https://gary23w.github.io/agent-garrett/#linux).

Verify the public key and fingerprint before adding it.

```sh
curl -fLsS https://linux.garrettstimpson.ca/agent-garrett-linux.asc -o agent-garrett-linux.asc &&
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
Server = https://linux.garrettstimpson.ca/arch/$arch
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

This repository holds public keys, signed metadata and package checksums. Publish manually through Cloudflare Workers Static Assets. The Worker serves only the files in the generated `public/` directory. Keep private signing keys outside this checkout.

1. Prepare and sign both CPUs’ repository indexes offline. Use `python3 build-indexes.py DIRECTORY_WITH_VERIFIED_PACKAGES` in a fresh staging directory with dpkg and createrepo_c installed. Keep pacman databases and signatures in binary form. Sign the Flatpak summary, commits and archive.
2. Use a clean checkout with the new signed `site/` files and updated SHA-256 manifests. Download the six native packages from the desktop release and the Flatpak archive with its detached signature from the Linux release. Use Python 3.11 or later, Git, GnuPG and Wrangler 4. Substitute the new version and the two download directories below.

```sh
python3 stage-feeds.py 1.1.57 /path/to/packages /path/to/catalog
wrangler deploy --dry-run
wrangler versions upload
```

3. Check the upload and deploy its version ID to the existing Worker with `wrangler versions deploy VERSION_ID@100%`. The existing custom domain stays attached. Use `python3 stage-feeds.py 1.1.57 /path/to/packages /path/to/catalog --verify-live` with the same inputs to compare every public response with the staged release.
4. Check the published feed with APT, DNF, pacman and Flatpak for both architectures. Verify package signatures, the software center catalog and an upgrade from the previous Flatpak release. Keep the previous Worker version available for rollback.

If you change a setup URL, update the file digests in the install instructions and the desktop repository’s package tests together.
