<p align="center">
  <img src="docs/readme/banner.jpg" alt="FruitBasket + FruitBasket SDK: the Home and Installed pages on the iFruit phone in GTA VI" width="100%">
</p>

<p align="center">
  <a href="https://github.com/hadobedo/FruitBasket/releases/latest"><img src="https://img.shields.io/github/v/release/hadobedo/FruitBasket?style=flat-square&color=d9a273&label=release" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-8a6a52?style=flat-square" alt="License: GPL-3.0"></a>
  <img src="https://img.shields.io/badge/PS5-jailbroken-5a8dee?style=flat-square" alt="PS5, jailbroken">
  <img src="https://img.shields.io/badge/GTA%20VI-01.002.001-444?style=flat-square" alt="GTA VI 01.002.001">
</p>

A package manager for the iFruit phone in GTA VI (jailbroken PS5). **FruitBasket** installs, updates and
removes packages from repos, in game; the **FruitBasket SDK** builds them.

- Packages: phone apps, `.elf` payloads (started at boot or with the game), and FruitBasket itself
- Debian-style repos (`Packages`), versions, depends; downloads checked by SHA-256
- Apps on the phone's home screen, opened and used like the game's own, with an optional home screen widget
- Get Apps, Installed and Sources tabs; updates and restart prompts in game

## Install

Needs an ELF loader on port 9021 and GTA VI (PPSA38500) 01.002.001.

1. Download `FruitBasket.elf` from the [latest release](https://github.com/hadobedo/FruitBasket/releases/latest).
2. Send it to port 9021 once per boot, before starting the game.
3. Open the phone: FruitBasket is on the home screen.

After that, everything updates from Installed, FruitBasket included (it finishes when the game closes).

## Packages

| Package | |
|---|---|
| **[FruityFish](https://github.com/hadobedo/FruityFish)** | Jellyfin music on the car radio |
| **Frame Gen** | [ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg)'s menu on the phone |
| **Hello World** | the smallest app |

The default repo is [FruitBasket-repo](https://github.com/hadobedo/FruitBasket-repo). Add more to
`/data/fruitbasket/sources.txt`, one GitHub repo page or HTTP(S) folder per line.

## Make a package

Needs the [PS5 payload SDK](https://github.com/ps5-payload-dev/sdk), `python3` (numpy, Pillow) and `nasm`.

```sh
make                                  # phoned and every app
make send APP=hello PS5=192.168.1.x   # run an app without installing it
make repo REPO=../my-repo             # a repo: push it to GitHub, add it as a source
make release                          # FruitBasket.elf and install-<app>.elf
```

Docs: [writing an app](docs/apps.md) · [pages and tabs](docs/pages.md) · [payload menus](docs/menus.md) ·
[internals](docs/internals.md). Examples: `apps/hello`, `apps/fruitbasket`, `apps/mvfg`, and
[FruityFish](https://github.com/hadobedo/FruityFish) `phone/` (an app in its own repo).

## Credits

[Cydia](https://github.com/autopear/Cydia) by saurik (the inspiration) ·
[Simple Icons](https://simpleicons.org) (CC0) · [PS5 payload SDK](https://github.com/ps5-payload-dev/sdk)

GPL-3.0 ([LICENSE](LICENSE)).
