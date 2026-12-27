#include <string.h>
#include <stdlib.h>
#pragma intrinsic(strcpy, strlen, abs)

typedef struct _SEQUENCE SEQUENCE;

typedef struct {
    char device_name[128];
    char driver_name[128];
    unsigned char IO[24];
} AIL_INI;

typedef struct {
    void *drvr;
    unsigned char pad0[4];
    unsigned char *dst;
    long timer;
    unsigned char pad1a[4];
    long lock_count;
    SEQUENCE *sequences;
    long n_sequences;
    long chan_state[16];
    SEQUENCE *chan_owner[16];
    unsigned char pad1b[0x100];
    long (__cdecl *event_trap)(void *mdi, SEQUENCE *S, long status, long d1, long d2);
    unsigned char pad1c[4];
    long msg_cnt;
    long msg_size;
    unsigned char pad2[0x20];
} MDI_DRIVER;

struct _SEQUENCE {
    MDI_DRIVER *driver;
    unsigned long status;
    unsigned char pad0a[4];
    void *RBRN;
    void *TIMB;
    void *EVNT;
    unsigned char *ICA;
    void *prefix_callback;
    void *trigger_callback;
    void *EOS;
    long loop_count;
    long interval_count;
    unsigned char pad2b[4];
    long volume;
    long volume_target;
    long volume_accum;
    long volume_period;
    long tempo_percent;
    long tempo_target;
    long tempo_accum;
    long tempo_period;
    unsigned char pad4a[4];
    long beat_count;
    long measure_count;
    long time_numerator;
    long time_step;
    long beat_accum;
    long beat_period;
    unsigned char pad4b[0x1c];
    long chan_map[16];
    unsigned char pad5a[4];
    unsigned char shadow[0xd0];
    void *event_trap;
    void *timbre_trap;
    unsigned char pad6a1[0x1a8];
    long vol_log[16];
    unsigned char pad6a2[0x180];
    long note_count;
    long note_chan[32];
    long note_num[32];
    unsigned char pad6b[0x80];
    long user_data[8];
    unsigned char pad7[0x20];
};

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
extern long __cdecl XMI_read_log(void *ctrl_log, long status, long num);
extern void * __cdecl AIL_install_driver(void *driver_image, unsigned long n_bytes);
extern MDI_DRIVER * __cdecl XMI_construct_MDI_driver(void *drvr, void *IO);
extern void __cdecl XMI_update_volume(SEQUENCE *S);
extern int __cdecl AIL_read_INI(AIL_INI *INI, char *filename);
extern MDI_DRIVER * __cdecl AIL_install_MDI_driver_file(char *filename, void *IO);
extern void __cdecl AIL_lock(void);
extern void __cdecl AIL_unlock(void);
extern void __cdecl XMI_send_channel_voice_message(SEQUENCE *S, long status, long d1, long d2, long flag);
extern void * __cdecl FILE_read(char *filename, void *dest);
extern unsigned long __cdecl FILE_size(char *filename);
extern void (*MEM_free)(void *ptr);
extern void __cdecl AIL_end_sequence(SEQUENCE *S);
extern void __cdecl AIL_release_timer_handle(long timer);
extern void __cdecl MEM_free_lock(void *ptr, unsigned long size);
extern int AIL_preference[];
extern unsigned char GTL_prefix[];
extern char AIL_error[];
extern long __cdecl AIL_lock_channel(MDI_DRIVER *mdi);
extern void __cdecl XMI_refresh_channel(SEQUENCE *S, long channel);
extern void __cdecl XMI_MIDI_message(MDI_DRIVER *mdi, long status, long d1, long d2);
extern long __cdecl AIL_background(void);
extern void __cdecl AIL_delay(long intervals);
extern void *memset(void *dst, int c, unsigned int n);
extern void __cdecl AIL_release_channel(MDI_DRIVER *mdi, long channel);

#pragma pack(1)
typedef struct {
    short IO;
    short IRQ;
    short DMA_8_bit;
    short DMA_16_bit;
    long IO_reserved[4];
} IO_PARMS;

typedef struct {
    unsigned char pad[0xc];
    unsigned long factory_default;
    unsigned short num_defaults;
    unsigned char pad2[4];
    IO_PARMS IO;
} VDI_HDR;
#pragma pack()

typedef struct {
    unsigned char pad[0xc];
    VDI_HDR *VHDR;
} AIL_DRIVER;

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


void * __cdecl AIL_API_register_prefix_callback(SEQUENCE *S, void *cb) {
    void *old;
    if (S == 0) {
        return 0;
    }
    old = S->prefix_callback;
    S->prefix_callback = cb;
    return old;
}

void * __cdecl AIL_API_register_trigger_callback(SEQUENCE *S, void *cb) {
    void *old;
    if (S == 0) {
        return 0;
    }
    old = S->trigger_callback;
    S->trigger_callback = cb;
    return old;
}

void * __cdecl AIL_API_register_sequence_callback(SEQUENCE *S, void *cb) {
    void *old;
    if (S == 0) {
        return 0;
    }
    old = S->EOS;
    S->EOS = cb;
    return old;
}

int __cdecl AIL_API_active_sequence_count(MDI_DRIVER *mdi) {
    int i, count = 0;
    for (i = 0; i < mdi->n_sequences; i++) {
        if (mdi->sequences[i].status == 4) {
            count++;
        }
    }
    return count;
}

long __cdecl AIL_API_controller_value(SEQUENCE *S, long channel, long controller_num) {
    if (S == 0) {
        return -1;
    }
    return XMI_read_log(&S->shadow[0], (channel - 1) | 0xb0, controller_num);
}

void __cdecl AIL_API_end_sequence(SEQUENCE *S) {
    if (S == 0 || S->status == 1) {
        return;
    }
    AIL_stop_sequence(S);
    S->status = 2;
}

long __cdecl AIL_API_channel_notes(SEQUENCE *S, long channel) {
    long i, count;
    if (S == 0) {
        return 0;
    }
    count = 0;
    for (i = 0; i < 16; i++) {
        if (S->note_chan[i] == channel - 1) {
            count++;
        }
    }
    return count;
}

MDI_DRIVER * __cdecl AIL_API_install_MDI_driver_image(void *driver_image, unsigned long n_bytes, void *IO) {
    void *drvr;
    MDI_DRIVER *mdi;
    drvr = AIL_install_driver(driver_image, n_bytes);
    if (drvr == 0) {
        return 0;
    }
    mdi = XMI_construct_MDI_driver(drvr, IO);
    if (mdi == 0) {
        AIL_uninstall_driver(drvr);
    }
    return mdi;
}


long __cdecl AIL_API_protect_timbre(MDI_DRIVER *mdi, long bank, long patch) {
    VDI_CALL VDI;
    VDI.CX = (short)((bank << 8) | patch);
    VDI.DX = 1;
    return AIL_call_driver(mdi->drvr, 0x505, &VDI, 0);
}

long __cdecl AIL_API_unprotect_timbre(MDI_DRIVER *mdi, long bank, long patch) {
    VDI_CALL VDI;
    VDI.CX = (short)((bank << 8) | patch);
    VDI.DX = 0;
    return AIL_call_driver(mdi->drvr, 0x505, &VDI, 0);
}

long __cdecl AIL_API_timbre_status(MDI_DRIVER *mdi, long bank, long patch) {
    VDI_CALL VDI;
    VDI.CX = (short)((bank << 8) | patch);
    return AIL_call_driver(mdi->drvr, 0x504, &VDI, 0);
}

void __cdecl AIL_API_start_sequence(SEQUENCE *S) {
    if (S == 0 || S->status == 1) {
        return;
    }
    AIL_stop_sequence(S);
    XMI_init_sequence_state(S);
    S->status = 4;
    S->EVNT = (unsigned char *)S->TIMB + 8;
}

void __cdecl XMI_update_volume(SEQUENCE *S) {
    long i;
    for (i = 0; i < 16; i++) {
        if (S->vol_log[i] != -1) {
            XMI_send_channel_voice_message(S, i | 0xb0, 7, S->vol_log[i], 0);
        }
    }
}

MDI_DRIVER * __cdecl AIL_API_install_MDI_INI(void) {
    AIL_INI INI;
    if (!AIL_read_INI(&INI, "MDI.INI")) {
        strcpy(AIL_error, "Unable to open file MDI.INI\n");
        return 0;
    }
    return AIL_install_MDI_driver_file(INI.driver_name, &INI.IO);
}

SEQUENCE * __cdecl AIL_API_allocate_sequence_handle(MDI_DRIVER *mdi) {
    int i;
    SEQUENCE *S;
    AIL_lock();
    for (i = 0; i < mdi->n_sequences; i++) {
        if (mdi->sequences[i].status == 1) {
            break;
        }
    }
    if (i == mdi->n_sequences) {
        strcpy(AIL_error, "Out of sequence handles\n");
        AIL_unlock();
        return 0;
    }
    S = &mdi->sequences[i];
    S->status = 2;
    XMI_init_sequence_state(S);
    AIL_unlock();
    return S;
}


MDI_DRIVER * __cdecl AIL_API_install_MDI_driver_file(char *filename, void *IO) {
    void *image;
    void *drvr;
    MDI_DRIVER *mdi;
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
    mdi = XMI_construct_MDI_driver(drvr, IO);
    if (mdi == 0) {
        AIL_uninstall_driver(drvr);
    }
    return mdi;
}

void __cdecl XMI_destroy_MDI_driver(MDI_DRIVER *mdi) {
    int i;
    for (i = 0; i < mdi->n_sequences; i++) {
        AIL_end_sequence(&mdi->sequences[i]);
    }
    AIL_release_timer_handle(mdi->timer);
    MEM_free_lock(mdi->sequences, mdi->n_sequences * sizeof(SEQUENCE));
    MEM_free_lock(mdi, sizeof(MDI_DRIVER));
}

void __cdecl AIL_API_sequence_position(SEQUENCE *S, long *beat_out, long *measure_out) {
    long i, beat, measure, accum;
    if (S == 0) {
        return;
    }
    S->driver->lock_count++;
    beat = S->beat_count;
    measure = S->measure_count;
    accum = S->beat_accum;
    for (i = 0; i < AIL_preference[13]; i++) {
        accum += S->time_step;
        if (accum >= S->beat_period) {
            beat++;
            accum -= S->beat_period;
            if (beat >= S->time_numerator) {
                measure++;
                beat = 0;
            }
        }
    }
    if (measure < 0) {
        measure = 0;
    }
    if (measure_out != 0) {
        *measure_out = measure;
    }
    if (beat_out != 0) {
        *beat_out = beat;
    }
    S->driver->lock_count--;
}


void __cdecl AIL_API_resume_sequence(SEQUENCE *S) {
    MDI_DRIVER *mdi;
    long i, ch;
    if (S == 0 || S->status != 8) {
        return;
    }
    mdi = S->driver;
    for (i = 0; i < 16; i++) {
        if (((long *)((unsigned char *)S + 0x190))[i] >= 64) {
            ch = AIL_lock_channel(mdi) - 1;
            if (ch == -1) {
                ch = i;
            }
            S->chan_map[i + 1] = ch;
        }
    }
    for (i = 0; i < 16; i++) {
        XMI_refresh_channel(S, i);
    }
    S->status = 4;
}

void __cdecl AIL_API_send_channel_voice_message(MDI_DRIVER *mdi, SEQUENCE *S, long status, long d1, long d2) {
    mdi->lock_count++;
    if (S == 0) {
        if (mdi->event_trap == 0 || !mdi->event_trap(mdi, 0, status, d1, d2)) {
            XMI_MIDI_message(mdi, status, d1, d2);
        }
    } else {
        XMI_send_channel_voice_message(S, status, d1, d2, 0);
    }
    XMI_flush_buffer(mdi);
    mdi->lock_count--;
}

void __cdecl XMI_flush_channel_notes(SEQUENCE *S, long channel) {
    long i;
    for (i = 0; i < 32; i++) {
        if (S->note_chan[i] == channel) {
            XMI_send_channel_voice_message(S, S->note_chan[i] | 0x80, S->note_num[i], 0, 0);
            S->note_chan[i] = -1;
        }
    }
    XMI_flush_buffer(S->driver);
}


void __cdecl XMI_flush_note_queue(SEQUENCE *S) {
    long i, count = 0;
    for (i = 0; i < 32; i++) {
        if (S->note_chan[i] != -1) {
            XMI_send_channel_voice_message(S, S->note_chan[i] | 0x80, S->note_num[i], 0, 0);
            S->note_chan[i] = -1;
            count++;
        }
    }
    S->note_count = 0;
    XMI_flush_buffer(S->driver);
    if (count && !AIL_background()) {
        AIL_delay(3);
    }
}

void __cdecl XMI_init_sequence_state(SEQUENCE *S) {
    long i;
    for (i = 0; i < 16; i++) {
        ((long *)((unsigned char *)S + 0x90))[i] = i;
    }
    memset((unsigned char *)S + 0xd0, -1, 0x440);
    for (i = 0; i < 4; i++) {
        ((long *)((unsigned char *)S + 0x80))[i] = -1;
    }
    for (i = 0; i < 32; i++) {
        S->note_chan[i] = -1;
    }
    S->note_count = 0;
    S->interval_count = 0;
    S->beat_count = 0;
    S->measure_count = -1;
    S->beat_accum = 0;
    S->time_step = 0;
    S->time_numerator = 4;
    S->beat_period = 0x7a1200;
    *(long *)((unsigned char *)S + 0x30) = 0;
    S->loop_count = 1;
}

void __cdecl AIL_API_stop_sequence(SEQUENCE *S) {
    MDI_DRIVER *mdi;
    long i, ch;
    if (S == 0 || S->status != 4) {
        return;
    }
    S->status = 8;
    XMI_flush_note_queue(S);
    mdi = S->driver;
    for (i = 0; i < 16; i++) {
        ch = ((long *)((unsigned char *)S + 0x90))[i];
        if (((long *)((unsigned char *)S + 0x410))[i] >= 64) {
            XMI_MIDI_message(mdi, 0xb0 | ch, 64, 0);
        }
        if (((long *)((unsigned char *)S + 0x1d0))[i] >= 64) {
            mdi->chan_state[ch] = 0;
        }
        if (((long *)((unsigned char *)S + 0x210))[i] >= 64) {
            XMI_MIDI_message(mdi, 0xb0 | ch, 112, 0);
        }
        if (((long *)((unsigned char *)S + 0x190))[i] >= 64) {
            AIL_release_channel(mdi, ch + 1);
        }
    }
}

void __cdecl AIL_API_send_sysex_message(MDI_DRIVER *mdi, unsigned char *buffer) {
    unsigned char *ptr;
    unsigned long len;
    mdi->lock_count++;
    ptr = buffer + 1;
    len = XMI_read_VLN(&ptr);
    len += (unsigned long)(ptr - buffer);
    XMI_sysex_message(mdi, buffer, len);
    mdi->lock_count--;
}

extern void __cdecl VMM_lock_range(void *p1, void *p2);
extern void __cdecl VMM_unlock_range(void *p1, void *p2);
extern void __cdecl VMM_lock(void *p, unsigned long size);
extern void __cdecl VMM_unlock(void *p, unsigned long size);
extern int locked;
extern unsigned char GTL_prefix[0x80];
extern int entry;
extern void *S;
extern int i;
extern int n;
extern int sequence_done;
extern int q;
extern int t;
extern int channel;
extern int status;
extern int type;
extern int len;
extern void *ptr;

void AILXMIDI_end(void);

void AILXMIDI_start(void) {
    if (!locked) {
        VMM_lock_range((void *)AILXMIDI_start, (void *)AILXMIDI_end);
        VMM_lock(GTL_prefix, 0x80);
        VMM_lock(&entry, 4);
        VMM_lock(&S, 4);
        VMM_lock(&i, 4);
        VMM_lock(&n, 4);
        VMM_lock(&sequence_done, 4);
        VMM_lock(&q, 4);
        VMM_lock(&t, 4);
        VMM_lock(&channel, 4);
        VMM_lock(&status, 4);
        VMM_lock(&type, 4);
        VMM_lock(&len, 4);
        VMM_lock(&ptr, 4);
        locked = 1;
    }
}

void AILXMIDI_end(void) {
    if (locked) {
        VMM_unlock_range((void *)AILXMIDI_start, (void *)AILXMIDI_end);
        VMM_unlock(GTL_prefix, 0x80);
        VMM_unlock(&entry, 4);
        VMM_unlock(&S, 4);
        VMM_unlock(&i, 4);
        VMM_unlock(&n, 4);
        VMM_unlock(&sequence_done, 4);
        VMM_unlock(&q, 4);
        VMM_unlock(&t, 4);
        VMM_unlock(&channel, 4);
        VMM_unlock(&status, 4);
        VMM_unlock(&type, 4);
        VMM_unlock(&len, 4);
        VMM_unlock(&ptr, 4);
        locked = 0;
    }
}

void __cdecl AIL_API_set_sequence_volume(SEQUENCE *S, long volume, long milliseconds) {
    if (S == 0) {
        return;
    }
    S->driver->lock_count++;
    S->volume_target = volume;
    if (S->volume == S->volume_target) {
        S->driver->lock_count--;
        return;
    }
    if (milliseconds == 0) {
        S->volume = S->volume_target;
    } else {
        S->volume_period = (milliseconds * 1000) / abs(S->volume - S->volume_target);
        S->volume_accum = 0;
    }
    XMI_update_volume(S);
    S->driver->lock_count--;
}

void __cdecl AIL_API_map_sequence_channel(SEQUENCE *S, int seq_channel, int new_channel)
{
    if (!S) {
        return;
    }
    S->chan_map[seq_channel] = new_channel - 1;
    if (S->driver->chan_state[new_channel - 1] == 1 && S->driver->chan_owner[new_channel - 1] != S) {
        S->driver->chan_owner[new_channel - 1] = S;
    }
}
