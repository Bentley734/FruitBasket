# Changelog

## 0.2.1

### Added
- Store updates itself: apps and payloads released on GitHub reach FruitBasket-repo hourly, or at once on release
- Repo mirrors phone apps from GitHub releases, not just payloads
- Payloads marked `"update": "live"` update mid-game (FruityMusic radio)
- PS5 popup when a payload update needs the game closed or a PS5 restart
- Package page says when an app or payload loads and updates

### Changed
- FruityMusic comes from its GitHub release instead of a local build
- Needs screen lists only what's missing
- phoned update no longer needs a game restart

### Fixed
- Closing an app no longer restores pictures onto textures the game reused ([#4](https://github.com/hadobedo/FruitBasket/pull/4), thanks [Bentley734](https://github.com/Bentley734))
- Picture writes that fail part-way get retried

## 0.2.0

### Added
- Live updates: phoned and apps update mid-game, payloads once the game closes. No reboot
- PS5 popup when an update needs the game closed
- "Needs FruitBasket 0.2.0" screen for apps on an older phoned
- Installed lists apps sent straight to the console (`make send`, test builds)
- Crash guard after 2 crashes in a row (`phoned/unguard` lifts it)
- SDK: `phone_page`, `phone_repeat`, stepper/slider rows
- SDK: `phone_code_alloc`, `phone_data_alloc`, `phone_code_write`, `phone_rodata_write` (+ `fb_*` versions)
- SDK: `PHONE_EV_GAME` / `phone_game_pid()` for game restarts
- SDK: native calls with the phone closed (NCREQ 4)
- SDK: credits logos

### Changed
- Limits raised: 96 events, 16 pages, 7 ints, 10 texts
- phoned's hooks moved out of the code padding VI-Patch uses
- Home screen card: full-width title, smaller buttons
- FruityFish radio renamed FruityMusic radio
- App icons cached, only re-fetched when they change
- Updating from 0.1 needs one game restart

### Fixed
- 0x8b crash on an updated app's screen
- Apps sharing a texture losing their pictures
- Crash when an app restarted as the phone opened
- "App area full" after many updates in one session
- Uninstalled app's tile opening another app
- Safer host memory copies, picture upload checks ([#1](https://github.com/hadobedo/FruitBasket/pull/1), [#2](https://github.com/hadobedo/FruitBasket/pull/2), thanks [Bentley734](https://github.com/Bentley734))

## 0.1

- First release
