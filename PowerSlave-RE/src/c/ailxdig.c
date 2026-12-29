typedef struct {
    int bank;
    int patch;
    unsigned char pad[0x18];
} WAVE_ENTRY;

typedef struct {
    unsigned char pad0[8];
    WAVE_ENTRY *library;
} WAVE_LIB;

typedef struct {
    unsigned char pad0[0x54];
    int pitch_lsb[16];
    int pitch_msb[16];
    unsigned char pad1[0xdc];
    WAVE_LIB *wave_lib;
    unsigned char pad2[0xe0];
    int chan_vol[16];
    int chan_pan[16];
    int chan_expr[16];
    unsigned char pad3[0x140];
    void *S[16];
    int n_voices;
    int V_chan[16];
    int V_note[16];
    int V_root_note[16];
    int V_sample_rate[16];
    int V_vol[16];
} XDIG_SYNTH;

extern void __cdecl VMM_lock_range(void *p1, void *p2);
extern void __cdecl VMM_unlock_range(void *p1, void *p2);
extern void __cdecl AIL_set_sample_volume(void *S, int vol);
extern void __cdecl AIL_set_sample_pan(void *S, int pan);

extern int locked;

void AILXDIG_end(void);

void AILXDIG_start(void) {
    if (!locked) {
        VMM_lock_range((void *)AILXDIG_start, (void *)AILXDIG_end);
        locked = 1;
    }
}

WAVE_ENTRY *WVL_search(WAVE_ENTRY *lib, int bank, int patch) {
    int i;
    for (i = 0; i < 0x200; i++, lib++) {
        if (lib->bank == -1) {
            break;
        }
        if (lib->bank == bank && lib->patch == patch) {
            return lib;
        }
    }
    return 0;
}

void XDIG_set_volume(XDIG_SYNTH *W, int voice) {
    int chan;
    chan = W->V_chan[voice];
    AIL_set_sample_volume(W->S[voice], (((W->chan_vol[chan] * W->chan_expr[chan]) / 127) * W->V_vol[voice]) / 127);
    AIL_set_sample_pan(W->S[voice], W->chan_pan[chan]);
}

int __cdecl XDIG_TIMB_trap(XDIG_SYNTH *W, int bank, int patch) {
    return WVL_search(W->wave_lib->library, bank, patch) != 0;
}

void AILXDIG_end(void) {
    if (locked) {
        VMM_unlock_range((void *)AILXDIG_start, (void *)AILXDIG_end);
        locked = 0;
    }
}
