// install.c - an app's installer payload (make release: build/install-<app>.elf). Writes the app's payload, app.json and optional icon.bc7
// into /data/fruitbasket/apps/<slug>/ (each to a temporary file, then renamed over the old one: an interrupted install
// leaves the old version whole), then starts a phone app through the ELF loader (the running one, if any, exits:
// the newest run of an app wins). phoned starts installed apps at its next start.
// Payload installers leave launch and update timing to phoned (kind/start/stop/running/update in app.json).
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
#include <stdbool.h>
#include <sys/stat.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include "proto.h"
#include "app_gen.h"
#include "install_gen.h"     // APP_ELF, APP_JSON, optional APP_ICON

#define DIR FB_APPS "/" APP_SLUG
int sceNotificationSend(int user, bool logged, const char *payload);

static void notify(const char *msg) {    // a system toast (as the payload SDK's notify sample)
    char j[1024];
    snprintf(j, sizeof j, "{\"rawData\":{\"viewTemplateType\":\"InteractiveToastTemplateB\",\"channelType\":\"Downloads\",\"useCaseId\":\"IDC\","
             "\"toastOverwriteType\":\"No\",\"isImmediate\":true,\"priority\":100,"
             "\"viewData\":{\"icon\":{\"type\":\"Predefined\",\"parameters\":{\"icon\":\"download\"}},\"message\":{\"body\":\"%s\"}},"
             "\"platformViews\":{\"previewDisabled\":{\"viewData\":{\"icon\":{\"type\":\"Predefined\",\"parameters\":{\"icon\":\"download\"}},\"message\":{\"body\":\"%s\"}}}}},"
             "\"createdDateTime\":\"2026-01-01T00:00:00.000Z\",\"localNotificationId\":\"%u\"}", msg, msg, (unsigned)getpid());
    sceNotificationSend(0xFE, true, j);
}
static int put(const char *name, const uint8_t *b, size_t n) {
    char tmp[160], dst[160]; snprintf(tmp, sizeof tmp, DIR "/.%s.tmp", name); snprintf(dst, sizeof dst, DIR "/%s", name);
    FILE *f = fopen(tmp, "wb"); if (!f) return -1;
    int ok = fwrite(b, 1, n, f) == n; ok &= fflush(f) == 0; fsync(fileno(f)); ok &= fclose(f) == 0;
    if (!ok || rename(tmp, dst)) { unlink(tmp); return -1; }
    return 0;
}
#ifndef APP_PAYLOAD
static int start(void) {
    int s = socket(AF_INET, SOCK_STREAM, 0); if (s < 0) return -1;
    struct sockaddr_in a; memset(&a, 0, sizeof a); a.sin_family = AF_INET; a.sin_port = htons(9021); a.sin_addr.s_addr = htonl(0x7f000001);
    int r = connect(s, (struct sockaddr *)&a, sizeof a) ? -1 : 0;
    for (size_t o = 0; !r && o < APP_ELF_SIZE; ) { ssize_t w = write(s, APP_ELF + o, APP_ELF_SIZE - o); if (w <= 0) r = -1; else o += w; }
    close(s); return r;
}
#endif
int main(void) {
    mkdir(FB_ROOT, 0777); mkdir(FB_APPS, 0777); mkdir(DIR, 0777);
    FILE *lg = fopen(DIR "/install.log", "a");
    int r = put("app.elf", APP_ELF, APP_ELF_SIZE) || put("app.json", APP_JSON, APP_JSON_SIZE);
#ifdef APP_ICON_SIZE
    r = r || put("icon.bc7", APP_ICON, APP_ICON_SIZE);
#endif
    char msg[160];
#ifdef APP_PAYLOAD
    snprintf(msg, sizeof msg, r ? "%s %s: install failed" : "%s %s installed; FruitBasket manages when it starts", APP_NAME, APP_VERSION);
#else
    int s = r ? -1 : start();
    snprintf(msg, sizeof msg, r ? "%s %s: install failed" : s ? "%s %s installed (not started: no ELF loader on 9021)" : "%s %s installed", APP_NAME, APP_VERSION);
#endif
    if (lg) { fprintf(lg, "%s (FruitBasket %s, %u bytes)\n", msg, FB_VERSION, (unsigned)APP_ELF_SIZE); fclose(lg); }
    notify(msg);
    return r;
}
