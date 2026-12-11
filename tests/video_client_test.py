"""Check that the SDK client sends the latest complete phone video frame."""

import argparse
from pathlib import Path
import subprocess


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--cc", default="clang")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
runtime = root / "sdk/runtime"
source = (runtime / "client.c").read_text(encoding="utf-8")
reregister = source[source.index("static void reregister("):source.index("void phone_require(")]
registration = source[source.index("static void send_reg("):source.index("static void send_screen(")]
video = source[source.index("// phone_picture():"):source.index("static void send_values(")]

harness = r'''
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "proto.h"
#include "pad_input.h"
#include "video_timing.h"

#define APP_NPICS 5
#define APP_SLUG slug
#define APP_NAME "Digamma"
#define APP_SINGLE 1
#define APP_GLYPH 15
#define APP_NEVENTS 1
#define APP_CARD 0
#define APP_CARD_ART 0
#define APP_NPAGES 1
#define APP_TABS 0
#define FB_DIGAMMA_FRAME_ICON 1
#define FB_DIGAMMA_SKIN_FALLBACK 1
static const char *slug = "digamma";
static const uint32_t APP_EVENT_HASH[APP_NEVENTS] = {1};
static const uint32_t page_size[APP_NPAGES] = {8}, *g_psz = page_size;
static const uint32_t g_scrsize = 8;
static uint8_t initial[2 * PH_CHUNK], frame[sizeof initial];
static const struct { uint64_t key; uint32_t size; uint16_t w, h; uint8_t fmt; const uint8_t *data; } APP_PICS[APP_NPICS] = {
    {1, sizeof initial, 256, 256, 0x62, initial},
    {2, PH_CHUNK, 128, 128, 0x62, initial},
    {3, PH_CHUNK, 128, 128, 0x62, initial},
    {4, PH_CHUNK, 128, 128, 0x62, initial},
    {5, PH_CHUNK, 128, 128, 0x62, initial},
};
static int g_npics = APP_NPICS, g_needs, g_live, g_focused, g_screen_ok, g_extended_pad;
static struct fb_pad_input g_pad;
static int g_reg = 1, g_fast_video = 1, g_smooth_video, g_deadline_video, packets, waits;
static int plexvideo, g_video_visible, g_plexvideo_30fps, g_digamma_skin_ready;
static double g_acked = 3.0, mock_now = 3.0;
static uint32_t g_picture_acks, g_token = 123;
static uint8_t submitted, generation, registrations;
static struct ph_reg last_registration;
static int plexvideo_client(void) { return plexvideo; }
static int phone_live(void) { return g_reg; }
static double phone_now(void) { return mock_now; }
static uint32_t build_id(void) { return 99; }
static void hdr(struct ph_hdr *h, int type, size_t len) {
    *h = (struct ph_hdr){ .type = type, .len = (uint16_t)len, .token = g_token };
}
static int tx(const void *bytes, size_t len) {
    const struct ph_hdr *header = bytes;
    if (header->type == PH_REG) {
        assert(len == sizeof last_registration);
        memcpy(&last_registration, bytes, len);
        registrations++;
        return 0;
    }
    const struct ph_pic *chunk = bytes;
    assert(chunk->h.type == PH_PIC && chunk->h.len == len);
    assert(chunk->n == PH_CHUNK && chunk->off < sizeof initial && chunk->idx == 0);
    assert(len == offsetof(struct ph_pic, data) + PH_CHUNK);
    submitted = chunk->data[0];
    generation = chunk->gen;
    packets++;
    return g_deadline_video && (packets & 1);
}
static void L(const char *format, ...) { (void)format; }
static void usleep(int usec) { assert(usec == 300); waits++; }
''' + reregister + registration + video + r'''

static void test_picture_fallback(void) {
    struct ph_ack ack = { .open = PH_CAP_DIGAMMA_VIDEO };
    g_reg = 0;
    send_reg();
    assert(registrations == 1 && last_registration.npics == APP_NPICS);
    assert(last_registration.pic_key[4] == APP_PICS[4].key);
    assert(!retry_digamma_pictures(&ack) && g_npics == APP_NPICS);

    ack.open = 0;
    slug = "plexvideo";
    assert(!retry_digamma_pictures(&ack));
    slug = "digamma";
    g_needs = 1;
    assert(!retry_digamma_pictures(&ack));
    g_needs = 0;
    g_reg = 1;
    assert(!retry_digamma_pictures(&ack));
    g_reg = 0;
    assert(registrations == 1 && last_registration.h.token == 123);

    g_pad.active = 1;
    assert(retry_digamma_pictures(&ack));
    assert(registrations == 2 && last_registration.npics == 1);
    assert(!g_pad.active);
    assert(last_registration.h.token != 123 && last_registration.h.token == g_token);
    assert(last_registration.build == 99 && last_registration.screen_size == g_scrsize);
    assert(last_registration.flags == (PH_REG_SINGLE | PH_REG_DIGAMMA_ICON));
    assert(last_registration.pic_key[0] == APP_PICS[0].key && last_registration.pic_size[0] == APP_PICS[0].size);
    assert(!last_registration.pic_key[1] && !last_registration.pic_size[1]);
    assert(!retry_digamma_pictures(&ack) && registrations == 2);
    assert(phone_picture(1, frame, PH_CHUNK) == -1);
    g_reg = g_fast_video = 1;
}

int main(void) {
    test_picture_fallback();
    memset(frame, 0x11, sizeof frame);
    assert(phone_picture(0, frame, sizeof frame) == 0);
    send_pics(0);
    assert(packets == 2 && waits == 2 && !submitted && !generation && g_presend[0] == 2);
    pics_tick(1.00);
    assert(packets == 2);

    g_picture_acks = 1;
    pics_tick(1.01);
    assert(packets == 4 && waits == 2 && submitted == 0x11 && generation == 1);
    memset(frame, 0x22, sizeof frame);
    assert(phone_picture(0, frame, sizeof frame) == 0);
    pics_tick(1.02);
    assert(packets == 4);
    memset(frame, 0x33, sizeof frame);
    assert(phone_picture(0, frame, sizeof frame) == 0);
    pics_tick(1.05);
    assert(packets == 6 && waits == 2 && submitted == 0x33 && generation == 3);
    pics_tick(1.09);
    assert(packets == 8 && submitted == 0x33 && !g_presend[0]);
    pics_tick(1.13);
    assert(packets == 8);

    g_fast_video = 0;
    memset(frame, 0x44, sizeof frame);
    assert(phone_picture(0, frame, sizeof frame) == 0);
    pics_tick(1.20);
    assert(packets == 8);
    pics_tick(1.41);
    assert(packets == 10 && waits == 4 && submitted == 0x44);
    assert(phone_video_interval() == FB_DIGAMMA_FALLBACK_SECONDS);

    g_smooth_video = g_fast_video = 1;
    assert(phone_video_native() && phone_video_interval() == FB_DIGAMMA_SMOOTH_SECONDS);
    memset(frame, 0x55, sizeof frame);
    assert(phone_picture(0, frame, sizeof frame) == 0);
    pics_tick(1.42);
    assert(packets == 12 && waits == 4 && submitted == 0x55);
    memset(frame, 0x66, sizeof frame);
    assert(phone_picture(0, frame, sizeof frame) == 0);
    pics_tick(1.43);
    assert(packets == 14 && waits == 4 && submitted == 0x66);
    pics_tick(1.45);
    assert(packets == 14);
    pics_tick(1.47);
    assert(packets == 16 && submitted == 0x66);
    pics_tick(1.51);
    assert(packets == 16 && !g_presend[0]);
    g_deadline_video = 1;
    assert(phone_video_deadline());
    memset(frame, 0x77, sizeof frame);
    assert(phone_picture(0, frame, sizeof frame) == 0);
    pics_tick(1.53);
    assert(video_datagrams == 2 && video_send_errors == 1);
    memset(frame, 0x88, sizeof frame);
    assert(phone_picture(0, frame, sizeof frame) == 0);
    assert(phone_picture(0, NULL, 0) == 0);
    pics_tick(1.55);
    assert(packets == 18 && !g_presend[0]);

    plexvideo = 1;
    g_smooth_video = g_deadline_video = 0;
    assert(phone_video_supported() && !phone_video_visible());
    assert(phone_video_interval() == FB_PLEXVIDEO_FRAME_SECONDS);
    memset(frame, 0x99, sizeof frame);
    assert(phone_picture(0, frame, sizeof frame) == 0);
    pics_tick(3.0);
    assert(packets == 18);
    g_video_visible = 1;
    assert(phone_video_visible());
    pics_tick(3.10);
    assert(packets == 20 && submitted == 0x99);
    memset(frame, 0xaa, sizeof frame);
    assert(phone_picture(0, frame, sizeof frame) == 0);
    pics_tick(3.14);
    assert(packets == 20);
    pics_tick(3.17);
    assert(packets == 22 && submitted == 0xaa);
    mock_now += 0.36;
    assert(!phone_video_visible() && phone_video_supported());
    g_video_visible = 0;
    assert(phone_picture(0, NULL, 0) == 0);
    pics_tick(3.25);
    assert(packets == 22 && !g_presend[0] && !g_pdata[0]);

    g_plexvideo_30fps = g_video_visible = 1;
    g_acked = mock_now = 4.0;
    assert(phone_video_interval() == FB_PLEXVIDEO_30_FRAME_SECONDS);
    int first = packets;
    for (unsigned i = 0; i < 120; ++i) {
        double now = 4.0 + i * FB_PLEXVIDEO_30_FRAME_SECONDS;
        if (i % 3 == 0) g_acked = now;
        mock_now = now;
        memset(frame, (int)i, sizeof frame);
        assert(phone_picture(0, frame, sizeof frame) == 0);
        pics_tick(now);
        assert(submitted == i && packets == first + (int)(2 * (i + 1)));
        pics_tick(now + .008);
        assert(packets == first + (int)(2 * (i + 1)));  // the retry stays out of a fresh frame's way
    }
    double retry = mock_now + 2 * FB_PLEXVIDEO_30_FRAME_SECONDS;
    pics_tick(retry - .001);
    assert(packets == first + 240);
    pics_tick(retry);
    assert(packets == first + 242 && !g_presend[0]);
    g_plexvideo_30fps = 0;
    assert(phone_video_interval() == FB_PLEXVIDEO_FRAME_SECONDS);
    plexvideo = 0; g_acked = mock_now; g_digamma_skin_ready = 1;
    assert(phone_digamma_skin_ready());
    mock_now += .36;
    assert(!phone_digamma_skin_ready());
    g_reg = 0;
    assert(!phone_video_supported() && !phone_video_visible());
    free(g_pdata[0]);
    puts("Video client preserves registration, coalesces queued frames, and sends 30 fps with bounded retries");
    return 0;
}
'''

build = root / "tests/build"
build.mkdir(parents=True, exist_ok=True)
c = build / "video_client_test.c"
exe = build / "video_client_test.exe"
c.write_text(harness, encoding="utf-8")
subprocess.run(
    [args.cc, "-std=c11", "-O2", "-Wall", "-Wextra", "-Werror", "-static", "-I", str(runtime), str(c), "-o", str(exe)],
    check=True,
)
subprocess.run([str(exe)], check=True)
