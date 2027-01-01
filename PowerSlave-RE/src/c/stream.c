#include "aildefs.h"
#include "keyboard.h"
#include <stdio.h>
#include <string.h>

#define BANK_SIZE 22050
#define SAMPLE_BYTES (BANK_SIZE / 10)

extern long __cdecl AIL_sample_buffer_ready(SAMPLE *sample);
extern void __cdecl AIL_load_sample_buffer(SAMPLE *sample, unsigned buffer,
                                           void *data, unsigned long length);
extern int SoundCardActive(void);

unsigned nFrames = 0;
int banktail = 0;
unsigned long lSoundBytesRead = 0;
unsigned long lSoundBytesUsed = 0;
short bReadFrame = 1;

#ifdef RELEASE_SEPT
unsigned char lh[32];
int bankptr;
unsigned char *bankbuf;
unsigned char *CurFrame;
#else
/* Retail places CurFrame before bankptr, then both sample buffers. */
#pragma data_seg("_BSS", "BSS")
unsigned char lh[32] = { 0 };
unsigned char *CurFrame = NULL;
int bankptr = 0;
unsigned char streambuf[2][SAMPLE_BYTES] = { 0 };
unsigned char bankbuf[BANK_SIZE] = { 0 };
#pragma data_seg()
#endif

extern short overscanindex;

extern short bNoCDCheck;
extern short nScreenWidth, nScreenHeight;
extern long waloff[];
extern void *dig;
#ifdef RELEASE_SEPT
extern void *_nmalloc(unsigned size);
extern void _nfree(void *block);
#endif

/* GetCDDriveLetter tests AX internally. Its two providers return a
 * full-width zero, one or drive number, and this caller tests EAX. */
extern int movieDrive(void);
#pragma aux movieDrive "GetCDDriveLetter_";
extern void loadtile(int tile);
extern void StartFadeIn(void);
extern short DoFadeIn(void);
extern void nextpage(void);
extern void rotatesprite(int x, int y, int z, short angle, short tile,
                         signed char shade, char pal, int stat,
                         int x1, int y1, int x2, int y2);
extern SAMPLE *__cdecl AIL_allocate_sample_handle(DIG_DRIVER *driver);
extern void __cdecl AIL_init_sample(SAMPLE *sample);
extern void __cdecl AIL_set_sample_type(SAMPLE *sample, long format, unsigned long flags);
extern void __cdecl AIL_set_sample_playback_rate(SAMPLE *sample, long rate);
extern void __cdecl AIL_set_sample_volume(SAMPLE *sample, long volume);
extern void __cdecl AIL_release_sample_handle(SAMPLE *sample);

/* PlayMovie supplies a file in ECX and a cursor pointer on the stack.
 * All three releases consume the stack slot without reading either argument.
 * Keep the submission size across the call that selects a free buffer. */
int serve_sample(SAMPLE *sample, unsigned char **buffers, int size,
                 FILE *file, int *position) {
    int bytes, slot;

#ifndef RELEASE_SEPT
    if (!SoundCardActive())
        return 1;
#endif
    bytes = size;
    slot = AIL_sample_buffer_ready(sample);
    if (slot != -1) {
        if (lSoundBytesRead == lSoundBytesUsed) {
            memset(buffers[slot], 0, size);
        } else {
            memcpy(buffers[slot], bankbuf + banktail, size);
            banktail += size;
            if (banktail >= BANK_SIZE)
                banktail -= BANK_SIZE;
            lSoundBytesUsed += size;
        }
        AIL_load_sample_buffer(sample, slot, buffers[slot], bytes);
        bReadFrame = 1;
        return 1;
    }
    return 0;
}

extern void DebugOut(const char *format, ...);
extern void MySetPalette(unsigned char *palette);

/* A complete block has a one-byte type and a four-byte length.
 * Image data is column-major. Offsets and runs fit the current tile. */
int ReadFrame(FILE *file) {
    unsigned char tag;
    unsigned char count;
    /* Preserve the byte slots passed to fread in each build. */
#ifdef RELEASE_SEPT
    unsigned char extra, skip;
#else
    unsigned char skip, extra;
#endif
    unsigned short column;
    int length;
    unsigned char palette[768];
    unsigned char *out;
    int copied;

    DebugOut("Reading frame %d...\n", (int)nFrames);
    bReadFrame = 0;
    nFrames++;
    while (fread(&tag, 1, 1, file)) {
        fread(&length, 1, 4, file);
        switch (tag) {
        case 1:
            fread(palette, 1, 768, file);
            fread(&extra, 1, 1, file);
            MySetPalette(palette);
            /* The original clears just the first four pixels. */
            memset(CurFrame, overscanindex, 4);
            break;
        case 3:
            DebugOut("Reading image block size %d...\n", length);
            out = CurFrame;
            if (!length)
                break;
            length -= fread(&column, 1, 2, file);
            out += column * 200;
            while (length > 0) {
                fread(&skip, 1, 1, file);
                fread(&count, 1, 1, file);
                length -= 2;
                out += skip;
                if (count) {
                    copied = fread(out, 1, count, file);
                    length -= copied;
                    out += copied;
                }
            }
            break;
        case 2:
            DebugOut("Reading sound block size %d...\n", length);
            if ((long)(lSoundBytesRead - lSoundBytesUsed) >= BANK_SIZE) {
                DebugOut("SOUND BUF FULL!\n");
                fseek(file, length, 1);
                break;
            }
            lSoundBytesRead += fread(bankbuf + bankptr, 1, length, file);
            bankptr += length;
            if (bankptr >= BANK_SIZE)
                bankptr -= BANK_SIZE;
            break;
        case 4:
            return 1;
        }
    }
    return 0;
}

/* The sole caller supplies a fixed short filename. September keeps
 * the bank after playback and frees the two sample buffers. */
void PlayMovie(const char *name) {
    FILE *file;
    short fade = 1;
#ifdef RELEASE_SEPT
    int size;
#endif
    SAMPLE *sample;
    int position;
    unsigned char *buffers[2];
    char path[200];
    short angle;
    int zoom;

    if (bNoCDCheck) {
        sprintf(path, "C:\\PS\\%s", name);
    } else {
        int code = movieDrive();
        short drive = code;
#ifdef RELEASE_SEPT
        if (!code)
            return;
        sprintf(path, "%c:\\%s", (signed char)drive, name);
#else
        if (!code)
            drive = 'C';
        sprintf(path, "%c:%s", (signed char)drive, name);
#endif
    }
    loadtile(764);
    CurFrame = (unsigned char *)waloff[764];
    file = fopen(path, "rb");
    if (!file) {
#ifdef RELEASE_SEPT
        DebugOut("Can't open movie file '%s'\n", path);
        return;
#else
        DebugOut("Can't open movie file '%s' on CD-ROM\n", path);
        file = fopen(name, "rb");
        if (!file) {
            DebugOut("Can't open movie file on hard drive\n");
            return;
        }
#endif
    }

    fread(lh, 1, sizeof(lh), file);
#ifdef RELEASE_SEPT
    size = SAMPLE_BYTES;
    buffers[0] = _nmalloc(size);
    buffers[1] = _nmalloc(size);
    memset(buffers[0], 0, size);
    memset(buffers[1], 0, size);
    bankbuf = _nmalloc(BANK_SIZE);
#else
    memset(streambuf[0], 0, SAMPLE_BYTES);
    memset(streambuf[1], 0, SAMPLE_BYTES);
    buffers[0] = streambuf[0];
    buffers[1] = streambuf[1];
#endif
    bankptr = 0;
#ifndef RELEASE_SEPT
    /* Keep the handle defined when sound is disabled. */
    sample = NULL;
    if (SoundCardActive())
#endif
    {
        sample = AIL_allocate_sample_handle(dig);
        AIL_init_sample(sample);
        AIL_set_sample_type(sample, 0, 0);
        AIL_set_sample_playback_rate(sample, BANK_SIZE);
        AIL_set_sample_volume(sample, 250);
    }
    KB_FlushKeyboardQueue();
    KB_ClearKeysDown();
    if (fade)
        StartFadeIn();
    angle = 1536;
    zoom = 0;
    if (ReadFrame(file)) {
        while (!KB_KeyWaiting()) {
#ifdef RELEASE_SEPT
            if (!serve_sample(sample, buffers, size, file, &position))
#else
            if (!serve_sample(sample, buffers, SAMPLE_BYTES, file, &position))
#endif
                continue;
            if (zoom < 65536)
                zoom += 2048;
            if (angle) {
                angle += 16;
                if ((int)angle == 2048)
                    angle = 0;
            }
            rotatesprite(160 << 16, 100 << 16, zoom, angle, 764, 0, 1, 2,
                         0, 0, nScreenWidth - 1, nScreenHeight - 1);
            if (fade)
                fade = DoFadeIn();
            nextpage();
            if (!ReadFrame(file))
                break;
        }
    }
    if (KB_KeyWaiting())
        KB_Getch();
#ifndef RELEASE_SEPT
    if (SoundCardActive())
#endif
        AIL_release_sample_handle(sample);
#ifdef RELEASE_SEPT
    _nfree(buffers[0]);
    _nfree(buffers[1]);
#endif
    fclose(file);
}
