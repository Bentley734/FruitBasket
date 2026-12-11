<p align="center">
  <img src="docs/readme/banner.jpg" alt="FruitBasket + FruitBasket SDK: the Home and Apps pages on the iFruit phone in GTA VI" width="100%">
</p>

[![Ko-fi](https://img.shields.io/badge/Ko--fi-support%20me-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/nicksworks)

**A package manager for your iFruit in GTA VI**

Download, update & remove apps & payloads from repos right from the in-game `cellphone`. Requires a jailbroken PS5. 

(Think Cydia, but on your in-game phone)

## How to use FruitBasket (to install apps)

1. Jailbreak & send `FruitBasket.elf` (from [Releases](../../releases/latest)), once per boot, before launching the game. You should see "FruitBasket is ready" if all went well.
3. Launch GTA VI (01.002.001) and open the phone. FruitBasket should be on the home screen.
4. Not there? Close and reopen the phone a few times. Still missing? Grab `/data/fruitbasket/phoned/phoned.log` (FTP) and [open an issue](../../issues/new) with it.

Get apps from Get Apps. Updates show up in Installed, even updates for FruitBasket itself.

## Apps

- **ps5-mvfg (fork)**: Sword_PDF's [ps5-mvfg](https://github.com/mastersword64/ps5-mvfg) frame generation
  ([my fork](https://github.com/hadobedo/ps5-mvfg)), with its menu on the phone. Made to run alongside FruitBasket and
  other mods like ViceTuner, VI-Patch and GTA6-FM. Should be merged into
  [Sword's main](https://github.com/mastersword64/ps5-mvfg) soon; this app will switch to that then.
- **[FruityFish](https://github.com/hadobedo/FruityFish)**: your Jellyfin music on the car radio.
- **Hello World**: SDK example, starting point for your own apps.

<p align="center">
  <img src="docs/readme/apps/mvfg.jpg" alt="ps5-mvfg (fork): the Frame Gen page" width="32%">
  <a href="https://github.com/hadobedo/FruityFish"><img src="docs/readme/apps/fruityfish.jpg" alt="FruityFish: now playing" width="32%"></a>
  <img src="docs/readme/apps/hello.jpg" alt="Hello World" width="32%">
</p>

I'm hosting my FruitBasket apps here [FruitBasket-repo](https://github.com/hadobedo/FruitBasket-repo), **if you wanna add your own apps/menus to the repo PLEASE PR!!!.** To add other repos, put their URLs in
`/data/fruitbasket/sources.txt`, one per line.

## How to make apps with the FruitBasket SDK

Needs the [PS5 payload SDK](https://github.com/ps5-payload-dev/sdk), `python3` (numpy, Pillow) and `nasm`.

```sh
make                                  # everything
make send APP=hello PS5=192.168.1.x   # try an app without installing it
make repo REPO=../my-repo             # your own repo (push it to GitHub, add it as a source)
make release                          # FruitBasket.elf
```

Start with [docs/apps.md](docs/apps.md) and `apps/hello`. More: [pages and tabs](docs/pages.md),
[payload menus](docs/menus.md), [internals](docs/internals.md).

### Build the phone host on Windows

From the repository root with the PS5 Payload SDK, LLVM-MinGW, NASM, Python, NumPy and Pillow installed, run:

```powershell
python sdk/tools/build_host_windows.py --sdk C:/path/to/ps5-payload-sdk --llvm C:/path/to/llvm-mingw/bin --nasm C:/path/to/nasm.exe
```

The script builds the host at `sdk/build/phoned.elf` with the FruitBasket app embedded. It writes the version to
`sdk/build/phoned.version`. Use `--dev` for the same timestamp suffix as `make DEV=1`.

## Credits

- saurik's [Cydia](https://github.com/autopear/Cydia), the inspiration
- Sword_PDF for [ps5-mvfg](https://github.com/mastersword64/ps5-mvfg)
- [Simple Icons](https://simpleicons.org) (CC0), [PS5 payload SDK](https://github.com/ps5-payload-dev/sdk)
- Made by [Nick's Works](https://x.com/Nicks_Works) (me!)

GPL-3.0 ([LICENSE](LICENSE)).
