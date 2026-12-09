// fbutil.h - small helpers shared by phoned and the FruitBasket app: versions, app.json fields, safe file writes.
#pragma once
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <string.h>
#include <unistd.h>

// versions: dotted numbers ("0.10" > "0.9"); other characters compare as text
static int fb_vercmp(const char *a, const char *b) {
    while (*a || *b) {
        if ((*a >= '0' && *a <= '9') && (*b >= '0' && *b <= '9')) {
            long x = strtol(a, (char **)&a, 10), y = strtol(b, (char **)&b, 10); if (x != y) return x < y ? -1 : 1;
        } else { if (*a != *b) return (unsigned char)*a < (unsigned char)*b ? -1 : 1; a++; b++; }
    }
    return 0;
}
// "key": "value" from an app.json (flat, as phonekit and FruitBasket write it); "" if absent
static void fb_json_str(const char *j, const char *key, char *out, size_t n) {
    char k[40]; snprintf(k, sizeof k, "\"%s\"", key); out[0] = 0;
    const char *p = j ? strstr(j, k) : NULL; if (!p) return;
    p = strchr(p + strlen(k), '"'); if (!p) return; p++;
    size_t m = 0; for (; *p && *p != '"' && m < n - 1; p++) { if (*p == '\\' && p[1]) p++; out[m++] = *p; } out[m] = 0;
}
// a whole file, NUL-terminated (NULL: missing); *n its size
static char *fb_slurp(const char *path, size_t max, size_t *n) {
    FILE *f = fopen(path, "rb"); if (!f) return NULL;
    char *b = malloc(max + 1); size_t k = b ? fread(b, 1, max, f) : 0; fclose(f);
    if (b) b[k] = 0; if (n) *n = k; return b;
}
// the console's boot time (seconds, wall clock): equal for every run within one boot (a payload's <dir>/booted)
static long fb_boot_time(void) { struct timespec m; clock_gettime(CLOCK_MONOTONIC, &m); return (long)time(NULL) - (long)m.tv_sec; }
// write a temporary file, then rename it over the old one (an interrupted write leaves the old file whole)
static int fb_put(const char *path, const void *b, size_t n) {
    char tmp[256]; snprintf(tmp, sizeof tmp, "%s.tmp", path);
    FILE *f = fopen(tmp, "wb"); if (!f) return -1;
    int ok = fwrite(b, 1, n, f) == n; ok &= fflush(f) == 0; fsync(fileno(f)); ok &= fclose(f) == 0;
    if (!ok || rename(tmp, path)) { unlink(tmp); return -1; }
    return 0;
}
