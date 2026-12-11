// payload_update_test.c - phoned replacing a running payload whose app.elf changed (host.c payload_update).
// payload_update_test.py puts host.c's functions in at the BODY marker. Mocks: the ELF loader, kill, the clock, the game.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/stat.h>
#include <utime.h>
#include <time.h>
/*@FBUTIL@*/
#include "sha256.h"
#define FB_APPS "tests/build/pu"
static int g_pid; static double g_now; static int sends, kills; static char lastlog[512];
#define L(...) (snprintf(lastlog, sizeof lastlog, __VA_ARGS__), printf("  log: %s\n", lastlog))
static double phone_now(void) { return g_now; }
static int elf_send(const char *p) { (void)p; sends++; return 0; }
static int fb_kill(const char *s) { (void)s; kills++; return 1; }
/*@LAUNCH@*/
/*@BODY@*/
static int fails;
#define CHECK(c) do { if (!(c)) { printf("FAIL line %d: %s\n", __LINE__, #c); fails++; } } while (0)
static char dir[256], elf[300];
static void write_elf(const char *body, long mtime) {
    FILE *f = fopen(elf, "w"); fputs(body, f); fclose(f);
    struct utimbuf u = {mtime, mtime}; utime(elf, &u);
}
int main(void) {
    const char *base = FB_APPS; system("rm -rf " FB_APPS); mkdir(base, 0777);
    snprintf(dir, sizeof dir, "%s/x", base); mkdir(dir, 0777); snprintf(elf, sizeof elf, "%s/app.elf", dir);
    struct launch l; memset(&l, 0, sizeof l);

    printf("unchanged: nothing\n");
    write_elf("build A", 1000); payload_started("x", elf);
    CHECK(!payload_update("x", elf, "boot", "kill", "", "name x", 1, &l)); CHECK(!sends && !kills);

    printf("touched, same bytes: nothing, record refreshed\n");
    write_elf("build A", 1100); memset(&l, 0, sizeof l);
    CHECK(!payload_update("x", elf, "boot", "kill", "", "name x", 1, &l)); CHECK(!sends && !kills);

    printf("changed while the game runs: waits\n");
    write_elf("build B", 1200); memset(&l, 0, sizeof l); g_pid = 77;
    CHECK(!payload_update("x", elf, "boot", "kill", "", "name x", 1, &l)); CHECK(l.upd == UPD_GAME && !kills);

    printf("game closed: kill, wait, send\n");
    g_pid = 0; g_now = 10;
    CHECK(payload_update("x", elf, "boot", "kill", "", "name x", 1, &l)); CHECK(kills == 1 && l.upd == UPD_ENDING && !sends);
    g_now = 12; CHECK(payload_update("x", elf, "boot", "kill", "", "name x", 1, &l)); CHECK(!sends);   // still running
    CHECK(payload_update("x", elf, "boot", "kill", "", "name x", 0, &l)); CHECK(sends == 1 && l.upd == UPD_NONE);
    CHECK(!payload_update("x", elf, "boot", "kill", "", "name x", 1, &l)); CHECK(sends == 1);   // the new one runs: nothing

    printf("takeover: just sent\n");
    write_elf("build C", 1300); sends = kills = 0;
    CHECK(payload_update("x", elf, "boot", "kill", "takeover", "name x", 1, &l)); CHECK(sends == 1 && !kills);
    CHECK(!payload_update("x", elf, "boot", "kill", "takeover", "name x", 1, &l)); CHECK(sends == 1);

    printf("clean: stop file, then game payload waits for the next game\n");
    write_elf("build D", 1400); sends = kills = 0;
    CHECK(payload_update("x", elf, "game", "clean", "", "udp 1", 1, &l)); { char p[300]; snprintf(p, sizeof p, "%s/stop", dir); CHECK(!access(p, F_OK)); }
    CHECK(payload_update("x", elf, "game", "clean", "", "udp 1", 0, &l)); CHECK(!sends && l.game == 0);
    { char p[300]; snprintf(p, sizeof p, "%s/stop", dir); CHECK(access(p, F_OK)); }

    printf("old copy never ends: stuck, no more tries\n");
    write_elf("build E", 1500); memset(&l, 0, sizeof l); g_now = 100; kills = 0;
    CHECK(payload_update("x", elf, "boot", "kill", "", "name x", 1, &l));
    g_now = 125; CHECK(payload_update("x", elf, "boot", "kill", "", "name x", 1, &l)); CHECK(l.upd == UPD_STUCK);
    CHECK(!payload_update("x", elf, "boot", "kill", "", "name x", 1, &l)); CHECK(kills == 1);

    printf("no stop/update: left until a restart\n");
    write_elf("build F", 1600); memset(&l, 0, sizeof l); kills = sends = 0;
    CHECK(!payload_update("x", elf, "boot", "", "", "name x", 1, &l)); CHECK(l.upd == UPD_NEVER && !kills && !sends);

    printf("no started record (older phoned): app.elf newer than booted counts\n");
    { char p[300]; snprintf(p, sizeof p, "%s/started", dir); unlink(p); snprintf(p, sizeof p, "%s/booted", dir);
      FILE *f = fopen(p, "w"); fputs("1\n", f); fclose(f); struct utimbuf u = {2000, 2000}; utime(p, &u); }
    write_elf("build G", 1990); memset(&l, 0, sizeof l); kills = 0;
    CHECK(!payload_update("x", elf, "boot", "kill", "", "name x", 1, &l)); CHECK(!kills);   // older than booted
    write_elf("build G", 2100); memset(&l, 0, sizeof l);
    CHECK(payload_update("x", elf, "boot", "kill", "", "name x", 1, &l)); CHECK(kills == 1);

    printf("not running: carry on as usual\n");
    write_elf("build H", 2200); memset(&l, 0, sizeof l);
    CHECK(!payload_update("x", elf, "boot", "kill", "", "name x", 0, &l));

    printf(fails ? "payload_update: %d failed\n" : "payload_update: all passed\n", fails);
    char cmd[300]; snprintf(cmd, sizeof cmd, "rm -rf %s", base); system(cmd);
    return fails != 0;
}
