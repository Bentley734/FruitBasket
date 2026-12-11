// phone.h - FruitBasket (GTA VI phone apps): the API for an app's C code (app.c).
//
// An app is its own payload: app.c + the client (client.c), which registers the app with the phone host (phoned, the
// resident payload that hooks the game) over UDP on 127.0.0.1 (proto.h). The host puts the app on the phone's home grid
// at the next phone open, shows its screen while its entry is opened and forwards its button events here. Start and stop
// apps at any time (several at once); a stopped app leaves the grid at the next phone open.
//
// Values the screen can show (bind them in layout.py with ui.INT(i) / ui.TEXT(i)):
//   ints  0..2, 4..6  (int32)                 e.g. a progress value, a 0/1 flag for an icon's alpha or visibility
//   texts 0..9  (UTF-8, up to 511 bytes)       e.g. labels, or a list ("~n~" between lines); longer text is cut at a
//                                             character boundary (text 3: the card's, short)
//   ints 4..6 and texts 6..9 need FruitBasket 0.2 (the build adds that requirement when the layout binds them)
// Set them any time (also before the host is running): the client keeps the latest values and sends them.
// (The models are shared by all apps: the host shows the values of the app whose grid entry has focus.)
#pragma once
#include <stdint.h>

// ---- implemented by the app ----
void app_init(void);             // once, when the payload starts (the host or the game may not be running yet)
void app_tick(double now);       // ~10 times a second (PHONE_TICK_S, client.c)
void app_event(int ev);          // a button posted one of the app's events (EV_* in app_gen.h, from layout.py), or with
                                 // App(card_controls=True) one of the card's buttons: PHONE_EV_CARD_PREV / _PLAYPAUSE / _NEXT
enum { PHONE_EV_CARD_PREV = 0xF0, PHONE_EV_CARD_PLAYPAUSE, PHONE_EV_CARD_NEXT };   // (= PH_EV_CARD + 0..2)
#define PHONE_EV_PAGE(n) (0xE0 + (n))
#define PHONE_EV_LEFT 0x80             // ev = PHONE_EV_LEFT | i: Left on an adjustable row (ui.adjustable) of event i;
#define PHONE_EV_IS_LEFT(ev) ((ev) >= 0x80 && (ev) < 0xE0)   // Right / Cross give plain i   // event: page n (0 = the first screen) was put on screen (e.g. fill its list)

// ---- provided by the client ----
#define PHONE_INTS  7
#define PHONE_TEXTS 10
void phone_int(int i, int32_t v);          // set int i (0..6; 3 = ui.NAV2)
void phone_text(int i, const char *utf8);  // set text i (0..9), up to 511 bytes ("~n~" = line break)
void phone_page(int n);                    // single-screen apps: show page n (its index: page 0, then the others in
                                           // number order, as PHONE_EV_PAGE counts) while the app is on screen; the
                                           // app gets PHONE_EV_PAGE(n) as for any page change. FruitBasket 0.2 (older: ignored)
uint32_t phone_host_caps(void);            // the host's PH_CAP_* (proto.h): PH_CAP_EXT = FruitBasket 0.2's limits; 0 = older
int phone_open_url(const char *url);      // the PS5's web browser on url (the game keeps running behind it); 0: ok
int phone_picture(int i, const void *bc7, uint32_t size);   // replace picture i (a layout.py slot: PIC_<NAME>) with these
                                           // pixels (BC7, its exact size); NULL = back to the built-in image. -1: bad size
void phone_card_hotkey(int on);            // card app: 1 = Triangle on the home screen opens it (prompt: its name)
void phone_card_show(int on);              // card app: 0 = its card is hidden from the home screen (default 1)
enum { PHONE_CARD_TITLE_W, PHONE_CARD_SUB_W, PHONE_CARD_BTN, PHONE_CARD_GAP, PHONE_CARD_CTL_BOTTOM, PHONE_CARD_CTL_RIGHT, PHONE_CARD_BAR_H, PHONE_CARD_NL };
void phone_card_layout(int i, int px);     // card app: the card's layout value i (framework.CARD_LAYOUT; pixels) while the
                                           // game runs, e.g. (PHONE_CARD_BAR_H, 0): no progress bar; px < 0: the host's
                                           // default. Starts as App(card_layout=...). FruitBasket 0.2 (older: ignored)
int phone_live(void);                      // 1 while the host has the app and the game's phone is ready for it
int phone_focused(void);                   // 1 while the app's grid entry has focus on the home screen
double phone_now(void);                    // seconds (wall clock, sub-second resolution)
int phone_repeat(void);                    // in app_event(): how many times the same event (and direction) came just
                                           // before this one, each within PHONE_REPEAT_S (0.35 s): 0 = a fresh press,
                                           // rising while the button is held or tapped fast. Fine steps at 0, coarse later
void phone_log(const char *fmt, ...) __attribute__((format(printf, 1, 2)));   // -> <dir>/<slug>.log
const char *phone_dir(void);               // /data/fruitbasket/apps/<slug>: the app's files, log + triggers
void phone_require(int i, int met);        // requirement i of App(requires=...) is there (1) or missing (0): while one
                                           // is missing (for 3 s) the app shows its "Needs" screen; unreported = met
int phone_needs(void);                     // 1 while the Needs screen is up
void phone_variant(int v);                 // with @app.variant: 1 = register the variant screens (e.g. a dark theme),
                                           // 0 = the app's own; applied once the app has been left (2 s without focus)
int phone_trigger(const char *name);       // <dir>/<name> exists: delete it and return 1 (handy for tests)
// triggers the client handles: <dir>/stop (leave the phone and exit)
