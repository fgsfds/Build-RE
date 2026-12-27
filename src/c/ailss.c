#include <string.h>
#pragma intrinsic(strcpy)

typedef struct _DIG_DRIVER DIG_DRIVER;

typedef struct {
    short AX, BX, CX, DX, SI, DI;
} VDI_CALL;

typedef struct {
    char device_name[128];
    char driver_name[128];
    unsigned char IO[24];
} AIL_INI;

typedef struct {
    DIG_DRIVER *driver;
    unsigned long status;
    void *start[2];
    unsigned long len[2];
    unsigned long pos[2];
    unsigned long done[2];
    long current_buffer;
    long loop_count;
    long loop_start;
    long format;
    unsigned long flags;
    long playback_rate;
    long volume;
    long pan;
    unsigned char pad1[12];
    int playing;
    unsigned char pad2[0x7f0];
    void *SOB;
    void *EOB;
    void *EOS;
    long user_data[8];
    unsigned long system_data[8];
} SAMPLE;

struct _DIG_DRIVER {
    void *drvr;                  /* +0x00 */
    unsigned char pad04[8];      /* +0x04 */
    int timer;                   /* +0x0c */
    long half_buffer_size;       /* +0x10 */
    long DMA_rate;               /* +0x14 */
    long hw_format;              /* +0x18 */
    unsigned long pad1c;         /* +0x1c */
    unsigned long DMA_seg;       /* +0x20 */
    unsigned long DMA_sel;       /* +0x24 */
    void *DMA_buf;               /* +0x28 */
    unsigned char pad2c[0x10];   /* +0x2c */
    long channels_per_sample;    /* +0x3c */
    long bytes_per_channel;      /* +0x40 */
    unsigned char pad44[8];      /* +0x44 */
    unsigned long build_size;    /* +0x4c */
    void *build_buffer;          /* +0x50 */
    int playing;                 /* +0x54 */
    int quiet;                   /* +0x58 */
    SAMPLE *samples;             /* +0x5c */
    int n_samples;               /* +0x60 */
    unsigned char pad64[0x24];   /* +0x64..0x87 -> sizeof(DIG_DRIVER) == 0x88 */
};

extern void __cdecl AIL_uninstall_driver(void *drvr);
extern int __cdecl AIL_call_driver(void *drvr, int fn, void *in, void *out);
extern void __cdecl SS_build_amplitude_tables(SAMPLE *S);
extern void * __cdecl AIL_install_driver(void *driver_image, unsigned long n_bytes);
extern DIG_DRIVER * __cdecl SS_construct_DIG_driver(void *drvr, void *IO);
extern int __cdecl AIL_read_INI(AIL_INI *INI, char *filename);
extern DIG_DRIVER * __cdecl AIL_install_DIG_driver_file(char *filename, void *IO);
extern void __cdecl AIL_lock(void);
extern void __cdecl AIL_unlock(void);
extern void __cdecl AIL_init_sample(SAMPLE *S);
extern void * __cdecl FILE_read(char *filename, void *dest);
extern unsigned long __cdecl FILE_size(char *filename);
extern void (*MEM_free)(void *ptr);
extern char AIL_error[];

extern void __cdecl MEM_free_DOS(void *ptr, unsigned long seg, unsigned long sel);
extern void __cdecl MEM_free_lock(void *ptr, unsigned long size);
extern void __cdecl AILSSA_flush_buffer(DIG_DRIVER *dig);
extern void __cdecl AILSSA_DMA_copy(DIG_DRIVER *dig, int which);
extern void __cdecl AIL_delay(int intervals);
extern void __cdecl AIL_release_timer_handle(int timer);
extern int AIL_preference[];

void __cdecl SS_start_DIG_driver_playback(DIG_DRIVER *dig) {
    VDI_CALL VDI;
    if (!dig->playing) {
        VDI.DX = (short)dig->hw_format;
        VDI.CX = (short)dig->DMA_rate;
        AIL_call_driver(dig->drvr, 0x401, &VDI, 0);
        dig->playing = 1;
    }
}

void __cdecl SS_stop_DIG_driver_playback(DIG_DRIVER *dig) {
    if (dig->playing) {
        AIL_call_driver(dig->drvr, 0x402, 0, 0);
        dig->playing = 0;
    }
}

void __cdecl AIL_API_uninstall_DIG_driver(DIG_DRIVER *dig) {
    AIL_uninstall_driver(dig->drvr);
}

int __cdecl AIL_API_active_sample_count(DIG_DRIVER *dig) {
    int i;
    int count;
    count = 0;
    for (i = 0; i < dig->n_samples; i++) {
        if (dig->samples[i].status == 4) {
            count++;
        }
    }
    return count;
}

void __cdecl AIL_API_release_sample_handle(SAMPLE *S) {
    if (S != 0) {
        S->status = 1;
    }
}

void __cdecl AIL_API_init_sample(SAMPLE *S) {
    if (S == 0) {
        return;
    }
    S->status = 2;
    S->start[0] = 0;
    S->len[0] = 0;
    S->pos[0] = 0;
    S->done[0] = 0;
    S->start[1] = 0;
    S->len[1] = 0;
    S->pos[1] = 0;
    S->done[1] = 1;
    S->current_buffer = 0;
    S->loop_count = -2;
    S->loop_start = 1;
    S->format = 0;
    S->flags = 0;
    S->playback_rate = 0x2b11;
    S->pan = 0x40;
    S->SOB = 0;
    S->EOB = 0;
    S->EOS = 0;
    S->volume = AIL_preference[5];
    SS_build_amplitude_tables(S);
}

unsigned long __cdecl AIL_API_sample_status(SAMPLE *S) {
    if (S == 0) {
        return 0;
    }
    return S->status;
}

void __cdecl AIL_API_set_sample_type(SAMPLE *S, long format, unsigned long flags) {
    if (S == 0) {
        return;
    }
    if (S->format != format || S->flags != flags) {
        S->format = format;
        S->flags = flags;
        SS_build_amplitude_tables(S);
    }
}

long __cdecl AIL_API_sample_playback_rate(SAMPLE *S) {
    if (S == 0) {
        return 0;
    }
    return S->playback_rate;
}

void __cdecl AIL_API_set_sample_playback_rate(SAMPLE *S, long rate) {
    if (S != 0) {
        S->playback_rate = rate;
    }
}

long __cdecl AIL_API_sample_volume(SAMPLE *S) {
    if (S == 0) {
        return 0;
    }
    return S->volume;
}

long __cdecl AIL_API_sample_pan(SAMPLE *S) {
    if (S == 0) {
        return 0;
    }
    return S->pan;
}

void __cdecl AIL_API_set_sample_pan(SAMPLE *S, long pan) {
    if (S == 0) {
        return;
    }
    if (pan != S->pan) {
        S->pan = pan;
        SS_build_amplitude_tables(S);
    }
}

unsigned long __cdecl AIL_API_sample_position(SAMPLE *S) {
    if (S == 0) {
        return 0;
    }
    return S->pos[S->current_buffer];
}

void __cdecl AIL_API_set_sample_position(SAMPLE *S, unsigned long pos) {
    if (S != 0) {
        S->pos[S->current_buffer] = pos;
    }
}

long __cdecl AIL_API_sample_loop_count(SAMPLE *S) {
    if (S == 0) {
        return -1;
    }
    return S->loop_start;
}

void __cdecl AIL_API_set_sample_loop_count(SAMPLE *S, long loop_count) {
    if (S != 0) {
        S->loop_start = loop_count;
    }
}

void __cdecl AIL_API_stop_sample(SAMPLE *S) {
    if (S != 0 && S->status == 4) {
        S->status = 8;
    }
}

void __cdecl AIL_API_resume_sample(SAMPLE *S) {
    if (S != 0 && S->status == 8) {
        S->status = 4;
    }
}

void * __cdecl AIL_API_register_SOB_callback(SAMPLE *S, void *cb) {
    void *old;
    if (S == 0) {
        return 0;
    }
    old = S->SOB;
    S->SOB = cb;
    return old;
}

void * __cdecl AIL_API_register_EOB_callback(SAMPLE *S, void *cb) {
    void *old;
    if (S == 0) {
        return 0;
    }
    old = S->EOB;
    S->EOB = cb;
    return old;
}

void * __cdecl AIL_API_register_EOS_callback(SAMPLE *S, void *cb) {
    void *old;
    if (S == 0) {
        return 0;
    }
    old = S->EOS;
    S->EOS = cb;
    return old;
}

void __cdecl AIL_API_set_sample_user_data(SAMPLE *S, unsigned int index, long value) {
    if (S != 0) {
        S->user_data[index] = value;
    }
}

long __cdecl AIL_API_sample_user_data(SAMPLE *S, unsigned int index) {
    if (S == 0) {
        return 0;
    }
    return S->user_data[index];
}

void __cdecl AIL_API_set_sample_volume(SAMPLE *S, long volume) {
    if (S != 0 && volume != S->volume) {
        S->volume = volume;
        SS_build_amplitude_tables(S);
    }
}

void __cdecl AIL_API_set_sample_address(SAMPLE *S, void *start, unsigned long len) {
    if (S != 0) {
        S->start[1] = 0;
        S->len[1] = 0;
        S->start[0] = start;
        S->len[0] = len;
    }
}

void __cdecl AIL_API_end_sample(SAMPLE *S) {
    if (S == 0) {
        return;
    }
    if (S->status == 1 || S->status == 2) {
        return;
    }
    S->status = 2;
    if (S->EOB != 0) {
        ((void (__cdecl *)(SAMPLE *))S->EOB)(S);
    }
    if (S->EOS != 0) {
        ((void (__cdecl *)(SAMPLE *))S->EOS)(S);
    }
}


DIG_DRIVER * __cdecl AIL_API_install_DIG_driver_image(void *driver_image, unsigned long n_bytes, void *IO) {
    void *drvr;
    DIG_DRIVER *dig;
    drvr = AIL_install_driver(driver_image, n_bytes);
    if (drvr == 0) {
        return 0;
    }
    dig = SS_construct_DIG_driver(drvr, IO);
    if (dig == 0) {
        AIL_uninstall_driver(drvr);
    }
    return dig;
}

void __cdecl SS_destroy_DIG_driver(DIG_DRIVER *dig) {
    if (dig->playing) {
        SS_stop_DIG_driver_playback(dig);
        AILSSA_flush_buffer(dig);
        AILSSA_DMA_copy(dig, 0);
        AILSSA_DMA_copy(dig, 1);
        AIL_delay(10);
    }
    AIL_release_timer_handle(dig->timer);
    MEM_free_DOS(dig->DMA_buf, dig->DMA_seg, dig->DMA_sel);
    MEM_free_lock(dig->samples, dig->n_samples * sizeof(SAMPLE));
    MEM_free_lock(dig->build_buffer, dig->build_size);
    MEM_free_lock(dig, sizeof(DIG_DRIVER));
}

void __cdecl AIL_API_start_sample(SAMPLE *S) {
    if (S == 0) return;
    if (S->status == 1) return;
    if (S->len[S->current_buffer] == 0) return;
    if (S->start[S->current_buffer] == 0) return;
    S->pos[S->current_buffer] = 0;
    S->status = 4;
    SS_start_DIG_driver_playback(S->driver);
}

DIG_DRIVER * __cdecl AIL_API_install_DIG_INI(void) {
    AIL_INI INI;
    if (!AIL_read_INI(&INI, "DIG.INI")) {
        strcpy(AIL_error, "Unable to open file DIG.INI\n");
        return 0;
    }
    return AIL_install_DIG_driver_file(INI.driver_name, &INI.IO);
}

long __cdecl AIL_API_sample_buffer_ready(SAMPLE *S) {
    if (S == 0) {
        return -1;
    }
    switch (S->loop_count) {
        case -2:
            S->done[1] = 0;
            S->loop_count = -1;
            return 0;
        case -1:
            S->loop_count = S->current_buffer;
            return 1;
        default:
            if (S->loop_count == S->current_buffer) {
                return -1;
            }
            S->loop_count = S->current_buffer;
            return S->current_buffer ^ 1;
    }
}

SAMPLE * __cdecl AIL_API_allocate_sample_handle(DIG_DRIVER *dig) {
    int i;
    SAMPLE *S;
    AIL_lock();
    for (i = 0; i < dig->n_samples; i++) {
        if (dig->samples[i].status == 1) {
            break;
        }
    }
    if (i == dig->n_samples) {
        strcpy(AIL_error, "Out of sample handles\n");
        AIL_unlock();
        return 0;
    }
    S = &dig->samples[i];
    AIL_init_sample(S);
    AIL_unlock();
    return S;
}


DIG_DRIVER * __cdecl AIL_API_install_DIG_driver_file(char *filename, void *IO) {
    void *image;
    void *drvr;
    DIG_DRIVER *dig;
    image = FILE_read(filename, 0);
    if (image == 0) {
        strcpy(AIL_error, "Driver file not found\n");
        return 0;
    }
    drvr = AIL_install_driver(image, FILE_size(filename));
    MEM_free(image);
    if (drvr == 0) {
        return 0;
    }
    dig = SS_construct_DIG_driver(drvr, IO);
    if (dig == 0) {
        AIL_uninstall_driver(drvr);
    }
    return dig;
}


extern void __cdecl VMM_lock_range(void *p1, void *p2);
extern void __cdecl VMM_unlock_range(void *p1, void *p2);
extern void __cdecl VMM_lock(void *p, unsigned long size);
extern void __cdecl VMM_unlock(void *p, unsigned long size);
extern void __cdecl AILSSA_VMM_lock(void);
extern int locked;
extern unsigned char pan_graph[0x80];
extern int entry;
extern void *dig;
extern unsigned char VDI[0xc];
extern int flags;
extern int cnt;
extern int n;
extern int current;
extern void *S;

void AILSS_end(void);

void AILSS_start(void) {
    if (!locked) {
        VMM_lock_range((void *)AILSS_start, (void *)AILSS_end);
        VMM_lock(pan_graph, 0x80);
        VMM_lock(&entry, 4);
        VMM_lock(&dig, 4);
        VMM_lock(VDI, 0xc);
        VMM_lock(&flags, 4);
        VMM_lock(&cnt, 4);
        VMM_lock(&n, 4);
        VMM_lock(&current, 4);
        VMM_lock(&S, 4);
        AILSSA_VMM_lock();
        locked = 1;
    }
}

void AILSS_end(void) {
    if (locked) {
        VMM_unlock_range((void *)AILSS_start, (void *)AILSS_end);
        VMM_unlock(pan_graph, 0x80);
        VMM_unlock(&entry, 4);
        VMM_unlock(&dig, 4);
        VMM_unlock(VDI, 0xc);
        VMM_unlock(&flags, 4);
        VMM_unlock(&cnt, 4);
        VMM_unlock(&n, 4);
        VMM_unlock(&current, 4);
        VMM_unlock(&S, 4);
        locked = 0;
    }
}
