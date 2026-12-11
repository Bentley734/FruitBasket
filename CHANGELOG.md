# Changelog

## 0.2.0

**Updates without restarting**
- phoned updates itself while the game runs. A new one just takes over, no reboot
- app updates show right away mid-game, no more 0x8b crash on an updated screen
- FruitBasket updates itself once you leave it
- first update from 0.1 still needs one game restart (0.1 doesn't have the springboards yet, and phoned's hooks moved). you get a PS5 popup telling you to close the game
- any phoned update that has to wait for the game to close pops up the same notice
- update texts in FruitBasket say when stuff takes over vs. needs a restart
- payloads update too: drop in a new app.elf (store or FTP) and phoned swaps the running copy once the game closes, no reboot

**Apps / SDK**
- the credits logos (X, Instagram, YouTube, Ko-fi, GitHub) ship with the SDK now
- `phone_page(n)`: apps can switch their own page
- up to 96 events (was 32)
- 16 pages for single-screen apps (was 8), page bindings past 32 spread over a second value
- more values: 7 ints, 10 texts (was 4 / 6)
- stepper / slider rows, held-button repeat (`phone_repeat`)
- apps that use 0.2 stuff show a "needs FruitBasket 0.2.0" screen on older phoned instead of breaking
- native calls with the phone closed (NCREQ 4, pinned to a script with NCSID), see docs/internals.md
- `phone_code_write` / `fb_code_write`: phoned writes your code into your block, no more page-table walking in apps
- `PHONE_EV_GAME` + `phone_game_pid()`: apps hear when the game restarts, so they can drop stale addresses
- `phone_rodata_write` / `fb_rodata_write`: phoned patches a few bytes of the game's read-only data (vtables etc.) for you, compare-and-write, one owner per spot
- code space for apps' own hooks: `phone_code_alloc` / `fbcode.h` (any payload) hands out game code memory nobody else uses, instead of everyone picking spots in the same padding as VI-Patch and co
- `phone_data_alloc` / `fb_data_alloc` the same for their data, from the game's own heap
- phoned's own hooks moved out of that padding too, into the same spare code space. They overlapped VI-Patch's Gyro aim, Freecam, Custom radio and Lucia swap code

**Home screen card**
- song title uses the whole width now, smaller skip / play buttons sit next to the subtitle, thinner progress bar

**FruitBasket app**
- Installed shows every app on the phone, incl. ones sent straight to the console (`make send`, test builds). They act like any other installed app, Uninstall stops + removes them
- FruityFish radio is now FruityMusic radio (same package, updates in place)
- app icons cached by hash: fetched once, only again when the icon actually changes. Old ones get cleaned up

**Fixes**
- page-bounded host memory copies, skip empty startup grid (#1, thanks Bentley734)
- shared logo textures no longer repaint back and forth between apps
- two apps whose pictures picked the same texture (FruityMusic + FruitBasket) both show their own now, instead of the second app losing all its pictures
- uninstalling an app with the phone open: its leftover tile doesn't open some other app anymore (it's gone next time the phone opens)
- "app area full" after a bunch of app updates in one session (blank app until restart): phoned moves to a fresh buffer instead
- crash when an app restarted right as you opened the phone (its tile + screen vanished for a sec). Now the old one stays until the new one is ready
- crash guard kicks in after 2 crashes in a row (`phoned/unguard` lifts it)

**Thanks**
- [Bentley734](https://github.com/Bentley734): safer phone host copies and startup grid refreshes ([#1](https://github.com/hadobedo/FruitBasket/pull/1)), picture upload checks ([#2](https://github.com/hadobedo/FruitBasket/pull/2))

## 0.1

- first release
