<p align="center">
  <img src="docs/readme/banner.jpg" alt="FruitBasket + FruitBasket SDK: the Home and Installed pages on the iFruit phone in GTA VI" width="100%">
</p>

[![Ko-fi](https://img.shields.io/badge/Ko--fi-support%20me-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/nicksworks)

**A package manager for the iFruit phone in GTA VI** (jailbroken PS5). Think Cydia, but on your phone in game :P
Get apps and payloads from repos, then install, update and remove them right from the phone.

## How to use

1. Jailbreak, with an ELF loader on port 9021.
2. Send `FruitBasket.elf` (from [Releases](../../releases/latest)) once per boot, before launching the game. You'll get
   "FruitBasket is ready".
3. Launch GTA VI (01.002.001) and open the phone. FruitBasket is on the home screen.

Get apps from Get Apps. Updates show up in Installed, FruitBasket's own included.

## Apps

- **ps5-mvfg (fork)**: Sword_PDF's [ps5-mvfg](https://github.com/mastersword64/ps5-mvfg) frame generation
  ([my fork](https://github.com/hadobedo/ps5-mvfg)), with its menu on the phone. Made to run alongside FruitBasket and
  other mods like ViceTuner, VI-Patch and GTA6-FM. Should be merged into
  [Sword's main](https://github.com/mastersword64/ps5-mvfg) soon; this app will switch to that then.
- **[FruityFish](https://github.com/hadobedo/FruityFish)**: your Jellyfin music on the car radio.
- **Hello World**: the smallest app, a starting point for your own.

They come from [FruitBasket-repo](https://github.com/hadobedo/FruitBasket-repo). To add other repos, put their URLs in
`/data/fruitbasket/sources.txt`, one per line.

## Make your own

Needs the [PS5 payload SDK](https://github.com/ps5-payload-dev/sdk), `python3` (numpy, Pillow) and `nasm`.

```sh
make                                  # everything
make send APP=hello PS5=192.168.1.x   # try an app without installing it
make repo REPO=../my-repo             # your own repo (push it to GitHub, add it as a source)
make release                          # FruitBasket.elf
```

Start with [docs/apps.md](docs/apps.md) and `apps/hello`. More: [pages and tabs](docs/pages.md),
[payload menus](docs/menus.md), [internals](docs/internals.md).

## Credits

- saurik's [Cydia](https://github.com/autopear/Cydia), the inspiration
- Sword_PDF for [ps5-mvfg](https://github.com/mastersword64/ps5-mvfg)
- [Simple Icons](https://simpleicons.org) (CC0), [PS5 payload SDK](https://github.com/ps5-payload-dev/sdk)
- Made by [Nick's Works](https://x.com/Nicks_Works) (me!)

GPL-3.0 ([LICENSE](LICENSE)).
