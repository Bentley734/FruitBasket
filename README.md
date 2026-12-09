<p align="center">
  <img src="docs/readme/banner.jpg" alt="FruitBasket + FruitBasket SDK: the store's Home and Installed pages on the iFruit phone in GTA VI" width="100%">
</p>

<p align="center">
  <a href="https://github.com/hadobedo/FruitBasket/releases/latest"><img src="https://img.shields.io/github/v/release/hadobedo/FruitBasket?style=flat-square&color=d9a273&label=release" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-8a6a52?style=flat-square" alt="License: GPL-3.0"></a>
  <img src="https://img.shields.io/badge/PS5-jailbroken-5a8dee?style=flat-square" alt="PS5, jailbroken">
  <img src="https://img.shields.io/badge/GTA%20VI-01.002.001-444?style=flat-square" alt="GTA VI 01.002.001">
</p>

**FruitBasket** puts custom apps on the iFruit phone in GTA VI on a jailbroken PS5. They sit on the phone's home
screen next to the game's own, open in the phone like the real ones, and are driven with the D-pad. The
**FruitBasket** app itself is the store: browse apps from online repos, install, update and remove them, all in game.

Apps are made with the **FruitBasket SDK**: a Python layout file and a small C program, no game files needed. Everything
is open source under the GPL-3.0.

## Highlights

| Feature | What you get |
|---|---|
| ▦ **Apps on the home screen** | Your apps join the phone's grid, with their own icon and name, and open full screen like the game's apps. |
| ⬇ **An app store in the phone** | Get Apps, Installed (with Update All) and Sources tabs. Downloads are checked against their SHA-256. |
| ♫ **Home screen widget** | One app at a time can own the home screen card: a title, a subtitle, artwork and play / pause / skip buttons. |
| ☰ **Real pages and tabs** | Pages switch in place, L1 / R1 change tabs, Circle goes back, and the selector lands on the first thing you'd press. |
| ⚙ **Payloads too** | A repo can also ship plain payloads (no phone app), started at boot or with each game. |
| ★ **Your own repo** | `make repo` builds a repo folder; host it anywhere over HTTPS, e.g. as a GitHub repo. |

## Getting started

**You need:**

- a jailbroken PS5 with an ELF loader on port 9021;
- GTA VI (PPSA38500) at version 01.002.001.

**Install:**

1. Download `FruitBasket.elf` from the latest **[release](https://github.com/hadobedo/FruitBasket/releases/latest)**.
2. Send it to port 9021 once per console boot, before starting the game. It installs (or repairs) the FruitBasket app
   and starts every app you installed.
3. Start the game and open the phone: FruitBasket is on the home screen. Apps lists what's available; Cross on an app
   opens its page, with Install.

**Updating:** FruitBasket shows updates in Installed. To update FruitBasket itself, send the new `FruitBasket.elf`.

Installed apps live in `/data/fruitbasket/apps/<slug>/`. To skip one at boot, create a file named `disabled` in its
folder.

## Apps

The default source is [FruitBasket-repo](https://github.com/hadobedo/FruitBasket-repo). Add other repos to
`/data/fruitbasket/sources.txt`, one URL per line: a GitHub repo's page (`https://github.com/<user>/<repo>`) or any
HTTP(S) folder.

| App | What it does |
|---|---|
| **FruitBasket** | The store. |
| **[FruityFish](https://github.com/hadobedo/FruityFish)** | Your Jellyfin music on the car radio, with Now Playing, Up Next, your library and a home screen widget. Not affiliated with Jellyfin. |
| **Frame Gen** | [ps5-mvfg](https://github.com/Swordpdf/ps5-mvfg)'s menu on the phone. |
| **Hello World** | The smallest FruitBasket app. |

## Make an app

Needs the [PS5 payload SDK](https://github.com/ps5-payload-dev/sdk), `python3` (numpy, Pillow) and `nasm`. No game files
are needed.

```sh
make                                  # phoned and every app (apps/*)
make send-host PS5=192.168.1.x        # send phoned
make send APP=hello PS5=192.168.1.x   # run an app without installing it
make release                          # release/: FruitBasket.elf (phoned + the FruitBasket app), install-<app>.elf
```

| Guide | |
|---|---|
| [Writing an app](docs/apps.md) | layout, values, events, pictures, the C API |
| [Pages, tabs and selection](docs/pages.md) | multi-page apps that feel right with a D-pad |
| [A payload's menu on the phone](docs/menus.md) | mirroring another payload's menu |
| [Internals](docs/internals.md) | how phoned hooks the phone |

| Example | Shows |
|---|---|
| `apps/hello` | one page, buttons, a bar |
| `apps/fruitbasket` | pages, a tab bar, grouped cells, paged lists, HTTPS downloads |
| [FruityFish](https://github.com/hadobedo/FruityFish) `phone/` | an app in its own repo (FruitBasket as a submodule), the home screen widget, a UDP client |
| `apps/mvfg` | another payload's menu |

## Host a repo

```sh
make repo REPO=../my-repo
```

Writes `Release` (the source's name), `Packages` (one entry per app: name, version, description, file, size, SHA-256)
and `apps/<slug>/<slug>_<version>.elf`. Push the folder to a public GitHub repo and add its page, `https://github.com/<user>/<repo>`, as a source (FruitBasket
reads the files of its default branch), or serve it from any HTTP(S) server. To list a free-software app in the default repo, see
[FruitBasket-repo](https://github.com/hadobedo/FruitBasket-repo).

Payloads can't read the console's root certificates, so FruitBasket accepts a server whose CA it can't check (any
other certificate error fails). Every download is checked against its SHA-256 in `Packages`.

## Credits

- FruitBasket is a homage to [Cydia](https://github.com/autopear/Cydia) by Jay Freeman (saurik): its look, and its
  Debian-style repos.
- Link logos: [Simple Icons](https://simpleicons.org) (CC0).
- Built on the [PS5 payload SDK](https://github.com/ps5-payload-dev/sdk).

## License

GPL-3.0 ([LICENSE](LICENSE)).
