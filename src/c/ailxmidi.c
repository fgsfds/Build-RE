#include <string.h>
#include <stdlib.h>
#pragma intrinsic(strcpy, strlen, abs)

#include "ailxmidi.h"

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
    memmove(mdi->dst->messages, message, (size > 0x200) ? 0x200 : size);
    mdi->msg_cnt++;
    XMI_flush_buffer(mdi);
}

unsigned long __cdecl XMI_read_VLN(unsigned char **ptr) {
    unsigned long val = 0;
    int i = 4;
    unsigned long c;
    /* The DOS reader advances after each read, at most four bytes. */
    do {
        c = **ptr;
        (*ptr)++;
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
    S->cursor = S->EVNT + 8;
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

EventTrap __cdecl AIL_API_register_event_callback(MDI_DRIVER *mdi, EventTrap cb) {
    EventTrap old;
    old = mdi->event_trap;
    mdi->event_trap = cb;
    return old;
}

TimbreTrap __cdecl AIL_API_register_timbre_callback(MDI_DRIVER *mdi, TimbreTrap cb) {
    TimbreTrap old;
    old = mdi->timbre_trap;
    mdi->timbre_trap = cb;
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
    return S->chan_map[channel - 1] + 1;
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
    return XMI_read_log(&S->shadow, (channel - 1) | 0xb0, controller_num);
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
    S->cursor = S->EVNT + 8;
}

void __cdecl XMI_update_volume(SEQUENCE *S) {
    long i;
    for (i = 0; i < 16; i++) {
        if (S->shadow.volume[i] != -1) {
            XMI_send_channel_voice_message(S, i | 0xb0, 7, S->shadow.volume[i], 0);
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
        if (S->shadow.lock[i] >= 64) {
            ch = AIL_lock_channel(mdi) - 1;
            if (ch == -1) {
                ch = i;
            }
            S->chan_map[i] = ch;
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
        S->chan_map[i] = i;
    }
    memset(&S->shadow, -1, sizeof(S->shadow));
    for (i = 0; i < 4; i++) {
        S->for_count[i] = -1;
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
    S->interval_accum = 0;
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
        ch = S->chan_map[i];
        if (S->shadow.sustain[i] >= 64) {
            XMI_MIDI_message(mdi, 0xb0 | ch, 64, 0);
        }
        if (S->shadow.protect[i] >= 64) {
            mdi->chan_state[ch] = 0;
        }
        if (S->shadow.voice_protect[i] >= 64) {
            XMI_MIDI_message(mdi, 0xb0 | ch, 112, 0);
        }
        if (S->shadow.lock[i] >= 64) {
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

void __cdecl AIL_API_map_sequence_channel(SEQUENCE *S, int seq_channel, int new_channel) {
    if (!S) {
        return;
    }
    S->chan_map[seq_channel - 1] = new_channel - 1;
    if (S->driver->chan_state[new_channel - 1] == 1 && S->driver->chan_owner[new_channel - 1] != S) {
        S->driver->chan_owner[new_channel - 1] = S;
    }
}

void __cdecl XMI_MIDI_message(MDI_DRIVER *mdi, long status, long d1, long d2) {
    unsigned long size = XMI_message_size(status);
    if (mdi->msg_size + size > 0x200) {
        XMI_flush_buffer(mdi);
    }
    mdi->dst->messages[mdi->msg_size++] = status & 255;
    mdi->dst->messages[mdi->msg_size++] = d1 & 255;
    if (size == 3) {
        mdi->dst->messages[mdi->msg_size++] = d2 & 255;
    }
    mdi->msg_cnt++;
}

long __cdecl XMI_read_log(ControllerLog *log, long status, long num) {
    long type = status & 0xf0;
    long ch = status & 15;
    switch (type) {
    case 0xc0: return log->program[ch];
    case 0xe0: return (long)(((unsigned long)log->bend_high[ch] << 7) | log->bend_low[ch]);
    case 0xb0:
        switch (num) {
        case 110: return log->lock[ch];
        case 111: return log->protect[ch];
        case 112: return log->voice_protect[ch];
        case 114: return log->bank[ch];
        case 115: return log->indirect[ch];
        case 119: return log->trigger[ch];
        case 1: return log->modulation[ch];
        case 7: return log->volume[ch];
        case 10: return log->pan[ch];
        case 11: return log->expression[ch];
        case 64: return log->sustain[ch];
        case 91: return log->reverb[ch];
        case 93: return log->chorus[ch];
        case 6: return log->data_entry[ch];
        }
    }
    return -1;
}

void __cdecl XMI_write_log(ControllerLog *log, long status, long d1, long d2) {
    long type = status & 0xf0;
    long ch = status & 15;
    switch (type) {
    case 0xc0:
        log->program[ch] = (unsigned char)d1;
        break;
    case 0xe0:
        log->bend_low[ch] = (unsigned char)d1;
        log->bend_high[ch] = (unsigned char)d2;
        break;
    case 0xb0:
        switch (d1) {
        case 110: log->lock[ch] = (unsigned char)d2; break;
        case 111: log->protect[ch] = (unsigned char)d2; break;
        case 112: log->voice_protect[ch] = (unsigned char)d2; break;
        case 114: log->bank[ch] = (unsigned char)d2; break;
        case 115: log->indirect[ch] = (unsigned char)d2; break;
        case 119: log->trigger[ch] = (unsigned char)d2; break;
        case 1: log->modulation[ch] = (unsigned char)d2; break;
        case 7: log->volume[ch] = (unsigned char)d2; break;
        case 10: log->pan[ch] = (unsigned char)d2; break;
        case 11: log->expression[ch] = (unsigned char)d2; break;
        case 64: log->sustain[ch] = (unsigned char)d2; break;
        case 91: log->reverb[ch] = (unsigned char)d2; break;
        case 93: log->chorus[ch] = (unsigned char)d2; break;
        case 6: log->data_entry[ch] = (unsigned char)d2; break;
        }
    }
}

void __cdecl XMI_refresh_channel(SEQUENCE *S, long channel) {
    if (S->shadow.bank[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 114, S->shadow.bank[channel], 0);
    }
    if (S->shadow.program[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xc0, S->shadow.program[channel], 0, 0);
    }
    if (S->shadow.bend_high[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xe0, S->shadow.bend_low[channel], S->shadow.bend_high[channel], 0);
    }
    if (S->shadow.protect[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 111, S->shadow.protect[channel], 0);
    }
    if (S->shadow.voice_protect[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 112, S->shadow.voice_protect[channel], 0);
    }
    if (S->shadow.modulation[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 1, S->shadow.modulation[channel], 0);
    }
    if (S->shadow.volume[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 7, S->shadow.volume[channel], 0);
    }
    if (S->shadow.pan[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 10, S->shadow.pan[channel], 0);
    }
    if (S->shadow.expression[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 11, S->shadow.expression[channel], 0);
    }
    if (S->shadow.sustain[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 64, S->shadow.sustain[channel], 0);
    }
    if (S->shadow.reverb[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 91, S->shadow.reverb[channel], 0);
    }
    if (S->shadow.chorus[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 93, S->shadow.chorus[channel], 0);
    }
    if (S->shadow.data_entry[channel] != -1) {
        XMI_send_channel_voice_message(S, channel | 0xb0, 6, S->shadow.data_entry[channel], 0);
    }
}

void __cdecl AIL_API_set_GTL_filename_prefix(const char *prefix) {
    long i;
    /* As in the DOS API, the caller supplies a nonempty name that fits. */
    strcpy((char *)GTL_prefix, prefix);
    for (i = strlen((char *)GTL_prefix) - 1; i; i--) {
        if ((int)GTL_prefix[i] == '\\') {
            if (i == strlen((char *)GTL_prefix) - 1) GTL_prefix[i] = 0;
            return;
        }
        if ((int)GTL_prefix[i] == '.') {
            GTL_prefix[i] = 0;
            return;
        }
    }
}

void __cdecl AIL_API_branch_index(SEQUENCE *S, long id) {
    long count, i;
    SequenceBranch *branches;
    if (!S || !S->RBRN) return;
    /* The chunk header is followed by a native count and packed records. */
    count = *(short *)(S->RBRN + 8);
    branches = (SequenceBranch *)(S->RBRN + 10);
    for (i = 0; i < count; i++) {
        if (branches[i].id == id) break;
    }
    if (i == count) return;
    S->cursor = S->EVNT + 8 + branches[i].offset;
    S->interval_count = 0;
    if (!AIL_preference[14]) {
        for (i = 0; i < 4; i++) S->for_count[i] = -1;
    }
}

void __cdecl AIL_API_set_sequence_tempo(SEQUENCE *S, long tempo, long milliseconds) {
    if (S == 0) {
        return;
    }
    S->driver->lock_count++;
    S->tempo_target = tempo;
    if (S->tempo_percent == S->tempo_target) {
        S->driver->lock_count--;
        return;
    }
    if (milliseconds == 0) {
        S->tempo_percent = S->tempo_target;
    } else {
        S->tempo_period = (milliseconds * 1000) / abs(S->tempo_percent - S->tempo_target);
        S->tempo_accum = 0;
    }
    S->driver->lock_count--;
}

long __cdecl XMI_attempt_MDI_detection(MDI_DRIVER *mdi, IO_PARMS *io) {
    IO_PARMS current = *io;
    VDI_HDR *header = ((AIL_DRIVER *)mdi->drvr)->VHDR;
    IO_PARMS *defaults;
    int i;

    if (header->num_defaults > 0) {
        defaults = (IO_PARMS *)(((header->factory_default >> 16) << 4) +
                                (header->factory_default & 0xffff));
        if ((long)current.IO < 1) current.IO = defaults->IO;
        if ((long)current.IRQ < 1) current.IRQ = defaults->IRQ;
        if ((long)current.DMA_8_bit < 1) current.DMA_8_bit = defaults->DMA_8_bit;
        if ((long)current.DMA_16_bit < 1) current.DMA_16_bit = defaults->DMA_16_bit;
        for (i = 0; i < 4; i++) {
            if (current.IO_reserved[i] < 1) current.IO_reserved[i] = defaults->IO_reserved[i];
        }
    }
    ((AIL_DRIVER *)mdi->drvr)->VHDR->IO = current;
    return AIL_call_driver(mdi->drvr, 0x304, 0, 0);
}

long __cdecl AIL_API_lock_channel(MDI_DRIVER *mdi) {
    long i, n, channel = -1, lowest = 0x7fffffffL;
    SEQUENCE *S;

    mdi->lock_count++;
    /* Both passes skip percussion (index 9) even with this driver's
     * narrower allocation range. The second also admits protected channels. */
    for (i = 8; i >= 1; i--) {
        if (i == 9 || mdi->chan_state[i] == 1 || mdi->chan_state[i] == 2) continue;
        if (lowest > mdi->active_notes[i]) {
            lowest = mdi->active_notes[i];
            channel = i;
        }
    }
    if (channel == -1) {
        long j;
        for (j = 8; j >= 1; j--) {
            if (j == 9 || mdi->chan_state[j] == 1) continue;
            if (lowest > mdi->active_notes[j]) {
                lowest = mdi->active_notes[j];
                channel = j;
            }
        }
    }
    if (channel == -1) {
        mdi->lock_count--;
        return 0;
    }
    XMI_MIDI_message(mdi, channel | 0xb0, 64, 0);
    S = mdi->sequences;
    for (n = mdi->n_sequences; n; n--, S++) {
        if (S->status == 1) continue;
        for (i = 0; i < 32; i++) {
            if (S->note_chan[i] != -1 && channel == S->chan_map[S->note_chan[i]]) {
                XMI_send_channel_voice_message(S, S->note_chan[i] | 0x80, S->note_num[i], 0, 0);
                S->note_chan[i] = -1;
            }
        }
    }
    mdi->chan_owner[channel] = 0;
    mdi->prior_state[channel] = mdi->chan_state[channel];
    mdi->chan_state[channel] = 1;
    mdi->prior_user[channel] = mdi->user[channel];
    mdi->lock_count--;
    return channel + 1;
}

void __cdecl AIL_API_release_channel(MDI_DRIVER *mdi, long number) {
    long i, n;
    SEQUENCE *S;
    long channel = number - 1;

    if (mdi->chan_state[channel] != 1) return;
    mdi->lock_count++;
    mdi->chan_state[channel] = mdi->prior_state[channel];
    mdi->user[channel] = mdi->prior_user[channel];
    XMI_MIDI_message(mdi, channel | 0xb0, 64, 0);
    for (n = mdi->n_sequences, S = mdi->sequences; n; n--, S++) {
        if (S->status == 1) continue;
        for (i = 0; i < 32; i++) {
            if (S->note_chan[i] != -1 && S->chan_map[S->note_chan[i]] == channel) {
                XMI_send_channel_voice_message(S, S->note_chan[i] | 0x80, S->note_num[i], 0, 0);
                S->note_chan[i] = -1;
            }
        }
    }
    if (mdi->prior_user[channel] && mdi->prior_user[channel]->status != 1) {
        XMI_refresh_channel(mdi->prior_user[channel], channel);
    }
    mdi->lock_count--;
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
