typedef struct {
    void *drvr;
    unsigned char pad0[4];
    unsigned char *dst;
    unsigned char pad1[0x19c];
    long msg_cnt;
    long msg_size;
} MDI_DRIVER;

typedef struct {
    MDI_DRIVER *driver;
    unsigned long status;
    unsigned char pad0[8];
    void *TIMB;
    void *EVNT;
    unsigned char *ICA;
    unsigned char pad1[12];
    long loop_count;
    unsigned char pad2[8];
    long volume;
    unsigned char pad3[12];
    long tempo_percent;
    unsigned char pad4[0x44];
    long chan_map[16];
    unsigned char pad5[0xd4];
    void *event_trap;
    void *timbre_trap;
    unsigned char pad6[0x4ec];
    long user_data[8];
} SEQUENCE;

typedef struct {
    short AX;
    short BX;
    short CX;
    short DX;
    short SI;
    short DI;
} VDI_CALL;

extern void __cdecl AIL_uninstall_driver(void *drvr);
extern long __cdecl AIL_call_driver(void *drvr, long fn, void *in, void *out);
extern void *memmove(void *dst, const void *src, unsigned int n);
extern void __cdecl XMI_init_sequence_state(SEQUENCE *S);
extern void __cdecl AIL_stop_sequence(SEQUENCE *S);

long __cdecl XMI_message_size(long status) {
    switch (status & 0xf0) {
        case 0x80:
        case 0x90:
        case 0xa0:
        case 0xb0:
        case 0xe0:
            return 3;
        case 0xc0:
        case 0xd0:
            return 2;
        default:
            return 0;
    }
}

void __cdecl XMI_flush_buffer(MDI_DRIVER *mdi) {
    VDI_CALL VDI;
    if (mdi->msg_cnt > 0) {
        VDI.CX = mdi->msg_cnt;
        AIL_call_driver(mdi->drvr, 0x502, &VDI, 0);
        mdi->msg_cnt = 0;
        mdi->msg_size = 0;
    }
}

void __cdecl XMI_MIDI_message(MDI_DRIVER *mdi, long status, long d1, long d2) {
    long size = XMI_message_size(status);
    if (mdi->msg_size + size > 0x200) {
        XMI_flush_buffer(mdi);
    }
    mdi->dst[0x100 + mdi->msg_size++] = (unsigned char)status;
    mdi->dst[0x100 + mdi->msg_size++] = (unsigned char)d1;
    if (size == 3) {
        mdi->dst[0x100 + mdi->msg_size++] = (unsigned char)d2;
    }
    mdi->msg_cnt++;
}

void __cdecl XMI_sysex_message(MDI_DRIVER *mdi, unsigned char *message, unsigned long size) {
    XMI_flush_buffer(mdi);
    memmove(mdi->dst + 0x100, message, (size > 0x200) ? 0x200 : size);
    mdi->msg_cnt++;
    XMI_flush_buffer(mdi);
}

unsigned long __cdecl XMI_read_VLN(unsigned char **ptr) {
    unsigned long val = 0;
    int i = 4;
    unsigned char c;
    do {
        c = *(*ptr)++;
        val = (val << 7) | (c & 0x7f);
        if (!(c & 0x80)) {
            break;
        }
    } while (--i);
    return val;
}

unsigned long __cdecl XMI_swap(unsigned long val) {
    return ((val & 0xff) << 24) + ((val & 0xff00) << 8) + ((val & 0xff0000) >> 8) + ((val & 0xff000000) >> 24);
}

void __cdecl XMI_rewind_sequence(SEQUENCE *S) {
    XMI_init_sequence_state(S);
    S->EVNT = (char *)S->TIMB + 8;
}

void __cdecl AIL_API_uninstall_MDI_driver(MDI_DRIVER *mdi) {
    AIL_uninstall_driver(mdi->drvr);
}

void __cdecl AIL_API_release_sequence_handle(SEQUENCE *S) {
    if (S != 0) {
        AIL_stop_sequence(S);
        S->status = 1;
    }
}

void __cdecl AIL_API_set_sequence_loop_count(SEQUENCE *S, long loop_count) {
    if (S != 0) {
        S->loop_count = loop_count;
    }
}

unsigned long __cdecl AIL_API_sequence_status(SEQUENCE *S) {
    if (S == 0) {
        return 0;
    }
    return S->status;
}

long __cdecl AIL_API_sequence_loop_count(SEQUENCE *S) {
    if (S == 0) {
        return -1;
    }
    return S->loop_count;
}

long __cdecl AIL_API_sequence_tempo(SEQUENCE *S) {
    if (S == 0) {
        return 0;
    }
    return S->tempo_percent;
}

long __cdecl AIL_API_sequence_volume(SEQUENCE *S) {
    if (S == 0) {
        return 0;
    }
    return S->volume;
}

void * __cdecl AIL_API_register_event_callback(SEQUENCE *S, void *cb) {
    void *old;
    old = S->event_trap;
    S->event_trap = cb;
    return old;
}

void * __cdecl AIL_API_register_timbre_callback(SEQUENCE *S, void *cb) {
    void *old;
    old = S->timbre_trap;
    S->timbre_trap = cb;
    return old;
}

void __cdecl AIL_API_set_sequence_user_data(SEQUENCE *S, unsigned int index, long value) {
    if (S != 0) {
        S->user_data[index] = value;
    }
}

long __cdecl AIL_API_sequence_user_data(SEQUENCE *S, unsigned int index) {
    if (S == 0) {
        return 0;
    }
    return S->user_data[index];
}

void __cdecl AIL_API_register_ICA_array(SEQUENCE *S, unsigned char *ICA) {
    if (S != 0) {
        S->ICA = ICA;
    }
}

long __cdecl AIL_API_true_sequence_channel(SEQUENCE *S, int channel) {
    if (S == 0) {
        return 0;
    }
    return S->chan_map[channel] + 1;
}
