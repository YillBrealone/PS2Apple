# PS2Apple

PS2Apple builds an iPhone or iPad app from a PlayStation 2 ISO. Choose a disc on macOS or Windows and build an IPA from its code.

---


## Download and build

| Platform | Release asset | Build setup |
| --- | --- | --- |
| macOS on Apple Silicon | [PS2Apple 1.0.1 DMG](https://github.com/royilkom-alt/PS2Apple/releases/download/v1.0.1/PS2Apple-1.0.1-Mac.dmg) | Drag PS2Apple into Applications. Install and open full Xcode once, then use **Install Everything** in PS2Apple. |
| Windows 11 x64 | [PS2Apple 1.0.1 EXE](https://github.com/royilkom-alt/PS2Apple/releases/download/v1.0.1/PS2Apple-1.0.1-Windows-x64.exe) | Run the portable EXE. The bundled compiler and linker build IPA files locally and offline. |

1. Download the build for your platform above. [Changelog](CHANGELOG.md)
2. Click **Choose ISO** and select your PS2 disc image and output folder. Click the build button after disc verification.
3. Sign and install the IPA on an iPhone or iPad running iOS or iPadOS 18 or later. For a desktop-built IPA, tap **Play** and select the original ISO in **Files** on first launch. A GitHub Actions IPA has the ISO bundled and opens it automatically. The launcher remembers a selected ISO and the game saves to its memory card.

### Build in GitHub Actions (no Mac/PC needed)

You can build an IPA on GitHub's standard hosted Intel macOS runner, which cross-compiles the app for ARM64 iPhone and iPad devices:

1. Make the repository **private** (or use a private fork) so the ISO download URL and generated game build are not exposed to the public. Never commit an ISO or signing credentials to the repository.
2. Put your own legally dumped ISO at an HTTPS URL that the runner can download. You can paste that URL into the optional `iso_url` field each time you run the workflow, leaving both secrets blank if the link is publicly downloadable. If the host requires bearer-token authentication, add `PS2_ISO_DOWNLOAD_TOKEN` as a repository Actions secret. For a private or signed URL you do not want recorded in the run inputs, save the URL as the `PS2_ISO_DOWNLOAD_URL` Actions secret instead and leave the input blank.
3. Open **Actions → Build iOS IPA → Run workflow**, provide the URL if you are not using the secret, and start the run. The workflow detects the disc and builds the matching supported profile (or uses the automatic AOT route).
4. When it finishes, download **PS2Apple-unsigned-IPA** from the run's **Artifacts** section. The sideload display name and metadata use the game's title, region, and serial, with a generated PS2-style title-card icon. This cloud-built IPA includes the original ISO and automatically uses it when you tap **Play**—you do not need to select the disc on first launch. It can be several gigabytes. The IPA is unsigned; signing and installing it on an iPhone still require an iOS signing/install method.

The cleanup workflow checks every five minutes and deletes the IPA build's entire Actions run—including its logs, inputs, and artifact—once the artifact is at least five hours old. GitHub's built-in artifact retention only supports whole days, so the cleanup is best-effort and GitHub may delay scheduled runs; it cannot guarantee deletion at exactly five hours. It also cannot remove copies already downloaded. Because this repository is public and the IPA now contains the full ISO, anyone can download and keep a copy while the artifact is available; deleting the run later cannot revoke copies. The URL entered in `iso_url` is also recorded in the run details. Use the `PS2_ISO_DOWNLOAD_URL` secret to avoid putting a sensitive URL in run inputs.

This uses GitHub's standard `macos-15-intel` hosted runner to cross-compile the ARM64 iOS app, avoiding the more capacity-constrained ARM64 runner pool. The workflow verifies the Intel runner, uses GitHub's preinstalled Xcode/CMake/Ninja tools plus a pinned Python 3.12, and selects the host-architecture-specific WASI SDK. If needed, set the repository Actions variable `PS2APPLE_MACOS_RUNNER` to another compatible Intel macOS runner label. ISO downloads and generated artifacts follow the repository's access permissions. This workflow does not publish game files as a release.

### Desktop updates

Install the v1.0.1 download above once to enable future updates. PS2Apple checks GitHub for a newer release for your platform and shows a notice in the app. It verifies the download and installs it when you quit from a writable folder. Use **Restart to Update** to install sooner or change the automatic setting in **Updates**. [Changelog](CHANGELOG.md)

   <!-- YouTube Full Tutorial Button -->
<div align="center">

  <h2>🎬 Full Installation & Setup Tutorial</h2>

  <p>
    Watch the complete step-by-step guide to port PS2 games to iOS and iPadOS using PS2Apple!
  </p>

  <a href="https://youtu.be/cWhA5msbWQg?si=NWis0_77FWibRkyh" target="_blank">
    <img
      src="https://img.shields.io/badge/FULL%20TUTORIAL%20YOUTUBE-WATCH%20NOW-FF0033?style=for-the-badge&logo=youtube&logoColor=white&labelColor=161B22"
      alt="Watch Full YouTube Tutorial"
      height="48"
    />
  </a>


</div>

<div align="center">

---

**Created by iSolution.**  
Subscribe for updates, new releases, and gameplay demos!

[![YouTube](https://img.shields.io/badge/YouTube-Subscribe-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/@iSolutional)
[![Discord](https://img.shields.io/badge/Discord-Join_Community-5865F2?style=for-the-badge&logo=discord&logoColor=white)](https://discord.gg/e58k5bkja3)

⭐ **Star this project on GitHub to support future development!**

</div>
---

## Tested by iSolution (Playable)

Tests ran on an **iPhone 17 Pro**. The table shows the FPS observed during gameplay on the USA editions below.

| Game | USA disc serial | Observed FPS |
| --- | --- | ---: |
| Black | `SLUS-21376` | 30–60 |
| Burnout 3: Takedown | `SLUS-21050` | 60 |
| Downhill Domination | `SCUS-97177` | 60 Tested on iPhone 14 Pro & iPhone 17 pro|
| Dragon Ball Z: Budokai Tenkaichi 3 | `SLUS-21678` | 60 Tested on iPhone 17 Pro & 45-50 iPhone 14 pro |
| Final Fantasy X | `SLUS-20312` | 60 |
| Guitar Hero II | `SLUS-21447` | 60 |
| Guitar Hero Encore: Rocks the ’80s | `SLUS-21586` | 60 |
| Harvest Moon: A Wonderful Life Special Edition | `SLUS-21171` | 60 |
| Kingdom Hearts | `SLUS-20370` | 60 |
| Mortal Kombat: Shaolin Monks | `SLUS-21087` | 60 |
| Resident Evil 4 | `SLUS-21134` | 30–60 |

**Tested by iSolution (Unstable)** · Tomb Raider: Underworld (USA, `SLUS-21858`) ran at 45–60 FPS in smoother sections and dropped to around 12 FPS with audio stutter in some fire effects.

## iPhone and iPad Requirements

| Hardware target | iPhone | iPad |
| --- | --- | --- |
| Suggested starting point for 30 FPS testing | iPhone 11 pro or 12 Pro (A14) | iPad (10th generation) or iPad Air (4th generation) |
| Suggested for more demanding games | iPhone 14 Pro or iPhone 15 series and later | iPad Air or iPad Pro with M1 or later |

iSolution verified gameplay on **iPhone 17 Pro**. See the [tested game list](#tested-by-isolution-playable) for per-game results. The hardware suggestions above are estimates pending gameplay tests.

### Install and Play

1. Sign and install the IPA generated by PS2Apple. For development-signed IPAs, enable [Developer Mode](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device).
2. Open the launcher and tap **Play**. A desktop-built IPA asks you to select the PS2 ISO in Files on first launch; a GitHub Actions IPA opens its bundled ISO automatically. Use the same game region and revision that you used to generate the IPA.
3. Make sure your device has enough room for the installed app. A cloud-built IPA includes the full ISO, so its installed size can be several gigabytes.

### Settings for Older Devices

If your launcher offers graphics settings, start with **Metal GPU**, **Reduced · 1×**, and **Half refresh**. Half refresh targets 30 FPS for NTSC games and 25 FPS for PAL games. Actual performance varies by game and scene.

## Test method

Build the IPA from the ISO, sign and install it on an iPhone 17 Pro, then select the same ISO and play past the intro and menus. Record the FPS observed during gameplay and any frame drops, audio glitches, or crashes.

Both desktop apps build for ARM64 iPhoneOS. PS2Apple uses ahead-of-time (AOT) compilation for its general build path and applies disc-specific fixes where available. Windows ISO-to-IPA validation covered Downhill Domination, Budokai Tenkaichi 3, and homebrew. Guitar Hero Encore passed a 6,900-frame Windows desktop boot check before its IPA was packaged. The gameplay FPS table reflects iSolution's iPhone 17 Pro tests with Mac-generated IPAs. [Windows validation details](CHANGELOG.md)

## Credits

PS2Apple uses [ps2-native-recomp](https://github.com/exoteric33/ps2-native-recomp/tree/e9a48aae8e0537f3a91d8584b2d78c6056723435) and builds on work from [Downhill Revived](https://github.com/skuza-oss/downhill-revived/tree/ac62c78def347e2911b1dad5df69cc534081a487) and [BT3-Recomp](https://github.com/z3xox/BT3-Recomp/tree/e22a34beb564e2d0f32bd60b02f0a95d9645ddcc). See the [component notices](licenses/README.md) for details. Use your own PS2 disc images.
