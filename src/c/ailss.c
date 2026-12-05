typedef struct _DIG_DRIVER DIG_DRIVER;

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
    unsigned long system_data[8];
} SAMPLE;

struct _DIG_DRIVER {
    void *drvr;
    unsigned char pad[0x58];
    SAMPLE *samples;
    int n_samples;
};

extern void __cdecl AIL_uninstall_driver(void *drvr);
extern int __cdecl AIL_call_driver(void *drvr, int fn, void *in, void *out);
extern void __cdecl SS_build_amplitude_tables(SAMPLE *S);

extern int AIL_preference[];

void __cdecl SS_start_DIG_driver_playback(SAMPLE *S) {
    struct {
        unsigned short seg;
        unsigned short off;
    } in_parms;
    unsigned char pad[8];

    if (!S->playing) {
        in_parms.off = (unsigned short)S->pos[0];
        in_parms.seg = (unsigned short)S->len[0];
        AIL_call_driver(S->driver->drvr, 0x401, &in_parms, 0);
        S->playing = 1;
    }
}

void __cdecl SS_stop_DIG_driver_playback(SAMPLE *S) {
    if (S->playing) {
        AIL_call_driver(S->driver->drvr, 0x402, 0, 0);
        S->playing = 0;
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
    S->system_data[0] = 0;
    S->system_data[1] = 0;
    S->system_data[2] = 0;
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
