"""Run the production picture paint and release code with simulated textures."""

import argparse
from pathlib import Path
import subprocess
import tempfile


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--cc", default="clang")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
runtime = root / "sdk/runtime"
host = (runtime / "host.c").read_text(encoding="utf-8")
pic = host[host.index("struct pic {"):host.index("} pic[PH_MAXPICS]")] + "};"
functions = host[host.index("static int pic_paint("):host.index("static void launch_note(")]

stubs = r'''
#define PH_MAXAPPS 2
static struct app {
    int used, npics;
    char slug[24];
    struct pic pic[1];
} A[PH_MAXAPPS];

enum { SIZE = 8192 };
static const uint64_t backing[] = { 0x100003, 0x200003 };
static uint8_t pixels[2][SIZE];
static unsigned active, writes, write_failure;
static uint64_t texture = 1;
static int g_pid = 1;

static void log_message(const char *format, ...) { (void)format; }
#define L(...) log_message(__VA_ARGS__)
static int live(void) { return 1; }
static void tex_probe(void) {}
static int pic_shared(uint64_t key) { return key == 2; }
static struct pic *pic_other(uint64_t key, const struct app *except) {
    for (int i = 0; i < PH_MAXAPPS; i++) {
        if (&A[i] != except && A[i].used && A[i].npics && A[i].pic[0].key == key)
            return &A[i].pic[0];
    }
    return NULL;
}
static int tex_taken(uint64_t tex, const struct pic *self) { (void)tex; (void)self; return 0; }
static uint64_t tex_find(const struct pic *p) { (void)p; return texture; }
static int tex_check(uint64_t tex, const struct pic *p, uint64_t *mem) {
    (void)p;
    if (tex != texture) return 0;
    *mem = backing[active];
    return 1;
}
static int dr(uint64_t mem, void *dst, size_t n) {
    assert(mem >= backing[active] && mem - backing[active] + n <= SIZE);
    memcpy(dst, pixels[active] + mem - backing[active], n);
    return 0;
}
static int dw(uint64_t mem, const void *src, size_t n) {
    assert(mem == backing[active] && n == SIZE);
    writes++;
    if (write_failure) {
        memcpy(pixels[active], src, n / 2);
        return -1;
    }
    memcpy(pixels[active], src, n);
    return 0;
}
'''

cases = r'''
static struct pic *add(int slot, uint64_t key, uint8_t value) {
    A[slot].used = A[slot].npics = 1;
    struct pic *p = &A[slot].pic[0];
    *p = (struct pic){.key = key, .size = SIZE, .done = 1};
    p->data = malloc(SIZE);
    assert(p->data);
    memset(p->data, value, SIZE);
    return p;
}

int main(void) {
    memset(pixels, 0x11, sizeof pixels);
    struct pic *p = add(0, 1, 0x22);
    pics_tick(1);
    assert(writes == 1 && p->painted[0]);
    memset(p->data, 0x33, SIZE);
    p->repaint = 1;   // a complete new upload arrived but has not been painted
    pics_release(&A[0]);
    assert(writes == 2 && pixels[0][4097] == 0x11);

    p = add(0, 1, 0x11);   // initially matches the stock texture
    pics_tick(2);
    assert(writes == 2);
    p->data[101] = 0x33;   // neither of the normal repaint sample positions
    p->repaint = 1;
    pics_tick(3);
    assert(writes == 3 && pixels[0][101] == 0x33);
    pics_release(&A[0]);
    assert(writes == 4 && pixels[0][101] == 0x11);

    p = add(0, 1, 0x22);
    pics_tick(4);
    pixels[0][101] = 0x44;   // changed by a different owner
    pics_release(&A[0]);
    assert(writes == 5 && pixels[0][101] == 0x44);

    memset(pixels, 0x11, sizeof pixels);
    p = add(0, 1, 0x22);
    pics_tick(5);
    texture++;
    pics_release(&A[0]);
    assert(writes == 6 && pixels[0][101] == 0x22);

    memset(pixels, 0x11, sizeof pixels);
    p = add(0, 1, 0x22);
    pics_tick(6);
    active = 1;   // game reloads the backing store for the same texture
    memset(pixels[1], 0x55, SIZE);
    pics_tick(7);
    pics_release(&A[0]);
    assert(writes == 9 && pixels[1][101] == 0x55);

    p = add(0, 2, 0x22);
    struct pic *other = add(1, 2, 0x22);
    pics_tick(8);
    assert(writes == 10 && p->orig && !other->orig);
    pics_release(&A[0]);
    assert(writes == 10 && other->orig && other->painted[0]);
    pics_release(&A[1]);
    assert(writes == 11 && pixels[1][101] == 0x55);

    p = add(0, 1, 0x22);
    write_failure = 1;
    pics_tick(9);
    assert(!p->painted[0]);
    pics_release(&A[0]);
    assert(writes == 12 && pixels[1][101] == 0x22 && pixels[1][SIZE - 1] == 0x55);

    puts("Picture restoration, pending repaints, reloads and shared ownership verified");
    return 0;
}
'''

with tempfile.TemporaryDirectory() as tmp:
    source = Path(tmp) / "picture_restore_test.c"
    binary = Path(tmp) / "picture_restore_test.exe"
    source.write_text('#include <assert.h>\n#include <stdlib.h>\n#include "sha256.h"\n' + pic + stubs + functions + cases,
                      encoding="utf-8")
    subprocess.run([args.cc, "-std=c11", "-Wall", "-Wextra", "-Werror", "-I", str(runtime), str(source),
                    "-o", str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
