#include "gameaud.h"

#define MUSIC_CAPACITY 72000L
extern unsigned char music_buffer[MUSIC_CAPACITY];
extern int music_enabled;
extern long kopen4load(char *, char);
extern long kfilelength(long);
extern long kread(long, void *, long);
extern void kclose(long);
/* Both Build kclose bodies save EDX, including the disk-file path. */
#pragma aux kclose modify exact [eax];

/* These register constraints emit no code. The loop argument is set
 * before kclose and remains live in EDX until MUSIC_PlaySong. */
extern int loop_edx(int);
#pragma aux loop_edx = parm [edx] value [edx] modify exact [];
extern unsigned char *buffer_edx(unsigned char *);
#pragma aux buffer_edx = parm [edx] value [edx] modify exact [];
extern long close_handle(long);
#pragma aux close_handle = parm [eax] value [eax] modify exact [];

void play_music_file(char *name)
{
    short handle;
    long size;
    int loop;
    long open_file;
    unsigned char *buffer;

    if (!music_enabled || NO_MUSIC_DEVICE || SKIP_NETWORK_MUSIC)
        return;
    handle = (short)kopen4load(name, 0);
    if (handle == -1)
        return;
    size = kfilelength(handle);
    if (size >= MUSIC_CAPACITY) {
        kclose(handle);
        return;
    }
    buffer = buffer_edx(music_buffer);
    kread(handle, buffer, size);
    open_file = close_handle(handle);
    loop = loop_edx(MUSIC_LoopSong);
    kclose(open_file);
    MUSIC_PlaySong(music_buffer, loop);
}
