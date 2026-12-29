#ifndef PS_AILXMIDI_H
#define PS_AILXMIDI_H

typedef struct _SEQUENCE SEQUENCE;

typedef struct {
    long program[16], bend_low[16], bend_high[16];
    long lock[16], protect[16], voice_protect[16];
    long bank[16], indirect[16], trigger[16];
    long modulation[16], volume[16], pan[16], expression[16];
    long sustain[16], reverb[16], chorus[16], data_entry[16];
} ControllerLog;

typedef long (__cdecl *EventTrap)(void *, SEQUENCE *, long, long, long);
typedef long (__cdecl *TimbreTrap)(void *, long, long);

typedef struct {
    char device_name[128];
    char driver_name[128];
    unsigned char IO[24];
} AIL_INI;

typedef struct {
    unsigned char reserved[256];
    unsigned char messages[512];
} DriverBuffers;

typedef struct {
    void *drvr;
    unsigned char pad0[4];
    DriverBuffers *dst;
    long timer;
    unsigned char pad1a[4];
    long lock_count;
    SEQUENCE *sequences;
    long n_sequences;
    long chan_state[16];
    SEQUENCE *chan_owner[16];
    SEQUENCE *prior_user[16];
    SEQUENCE *user[16];
    long prior_state[16];
    long active_notes[16];
    EventTrap event_trap;
    TimbreTrap timbre_trap;
    long msg_cnt;
    long msg_size;
    unsigned char pad2[0x20];
} MDI_DRIVER;

struct _SEQUENCE {
    MDI_DRIVER *driver;
    unsigned long status;
    unsigned char *TIMB, *RBRN, *EVNT, *cursor;
    unsigned char *ICA;
    void *prefix_callback;
    void *trigger_callback;
    void *EOS;
    long loop_count;
    long interval_count;
    long interval_accum;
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
    /* FOR/NEXT state precedes the zero-based channel map. */
    unsigned char *for_ptr[4];
    long for_count[4];
    long chan_map[16];
    ControllerLog shadow;
    long note_count;
    long note_chan[32];
    long note_num[32];
    long note_duration[32];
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

#pragma pack(1)
typedef struct {
    unsigned short id;
    unsigned long offset;
} SequenceBranch;
#pragma pack()

#define XMI_OFF(t, field) ((unsigned)&((t *)0)->field)
typedef char XMISequenceLayout[
    sizeof(ControllerLog) == 1088 && sizeof(SEQUENCE) == 1748 &&
    XMI_OFF(SEQUENCE, for_ptr) == 112 && XMI_OFF(SEQUENCE, note_duration) == 1556 &&
    XMI_OFF(SEQUENCE, for_count) == 128 && XMI_OFF(SEQUENCE, chan_map) == 144 &&
    XMI_OFF(SEQUENCE, shadow) == 208 && XMI_OFF(SEQUENCE, note_count) == 1296 &&
    XMI_OFF(SEQUENCE, note_chan) == 1300 && XMI_OFF(SEQUENCE, note_num) == 1428 ? 1 : -1
];
typedef char XMIDriverLayout[
    sizeof(MDI_DRIVER) == 464 && sizeof(IO_PARMS) == 24 && sizeof(SequenceBranch) == 6 &&
    XMI_OFF(VDI_HDR, IO) == 22 && XMI_OFF(VDI_HDR, factory_default) == 12 &&
    XMI_OFF(MDI_DRIVER, prior_user) == 160 && XMI_OFF(MDI_DRIVER, active_notes) == 352 &&
    XMI_OFF(MDI_DRIVER, event_trap) == 416 && XMI_OFF(MDI_DRIVER, timbre_trap) == 420 &&
    XMI_OFF(MDI_DRIVER, msg_size) == 428 && XMI_OFF(DriverBuffers, messages) == 256 ? 1 : -1
];
#undef XMI_OFF

/* AIL services and driver globals shared with the timer code. */
extern void __cdecl AIL_uninstall_driver(void *drvr);
extern long __cdecl AIL_call_driver(void *drvr, long fn, void *in, void *out);
extern void __cdecl AIL_stop_sequence(SEQUENCE *S);
extern void * __cdecl AIL_install_driver(void *driver_image, unsigned long n_bytes);
extern MDI_DRIVER * __cdecl XMI_construct_MDI_driver(void *drvr, void *IO);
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
extern char AIL_error[];
extern long __cdecl AIL_lock_channel(MDI_DRIVER *mdi);
extern long __cdecl AIL_background(void);
extern void __cdecl AIL_delay(long intervals);
extern void __cdecl AIL_release_channel(MDI_DRIVER *mdi, long channel);

extern void __cdecl VMM_lock_range(void *p1, void *p2);
extern void __cdecl VMM_unlock_range(void *p1, void *p2);
extern void __cdecl VMM_lock(void *p, unsigned long size);
extern void __cdecl VMM_unlock(void *p, unsigned long size);
extern int locked;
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

extern unsigned char GTL_prefix[128];

long __cdecl XMI_message_size(long status);
void __cdecl XMI_flush_buffer(MDI_DRIVER *mdi);
void __cdecl XMI_sysex_message(MDI_DRIVER *mdi, unsigned char *message, unsigned long size);
unsigned long __cdecl XMI_read_VLN(unsigned char **ptr);
unsigned long __cdecl XMI_swap(unsigned long val);
void __cdecl XMI_rewind_sequence(SEQUENCE *S);
void __cdecl AIL_API_uninstall_MDI_driver(MDI_DRIVER *mdi);
void __cdecl AIL_API_release_sequence_handle(SEQUENCE *S);
void __cdecl AIL_API_set_sequence_loop_count(SEQUENCE *S, long loop_count);
unsigned long __cdecl AIL_API_sequence_status(SEQUENCE *S);
long __cdecl AIL_API_sequence_loop_count(SEQUENCE *S);
long __cdecl AIL_API_sequence_tempo(SEQUENCE *S);
long __cdecl AIL_API_sequence_volume(SEQUENCE *S);
EventTrap __cdecl AIL_API_register_event_callback(MDI_DRIVER *mdi, EventTrap cb);
TimbreTrap __cdecl AIL_API_register_timbre_callback(MDI_DRIVER *mdi, TimbreTrap cb);
void __cdecl AIL_API_set_sequence_user_data(SEQUENCE *S, unsigned int index, long value);
long __cdecl AIL_API_sequence_user_data(SEQUENCE *S, unsigned int index);
void __cdecl AIL_API_register_ICA_array(SEQUENCE *S, unsigned char *ICA);
long __cdecl AIL_API_true_sequence_channel(SEQUENCE *S, int channel);
void * __cdecl AIL_API_register_prefix_callback(SEQUENCE *S, void *cb);
void * __cdecl AIL_API_register_trigger_callback(SEQUENCE *S, void *cb);
void * __cdecl AIL_API_register_sequence_callback(SEQUENCE *S, void *cb);
int __cdecl AIL_API_active_sequence_count(MDI_DRIVER *mdi);
long __cdecl AIL_API_controller_value(SEQUENCE *S, long channel, long controller_num);
void __cdecl AIL_API_end_sequence(SEQUENCE *S);
long __cdecl AIL_API_channel_notes(SEQUENCE *S, long channel);
MDI_DRIVER * __cdecl AIL_API_install_MDI_driver_image(void *driver_image, unsigned long n_bytes, void *IO);
long __cdecl AIL_API_protect_timbre(MDI_DRIVER *mdi, long bank, long patch);
long __cdecl AIL_API_unprotect_timbre(MDI_DRIVER *mdi, long bank, long patch);
long __cdecl AIL_API_timbre_status(MDI_DRIVER *mdi, long bank, long patch);
void __cdecl AIL_API_start_sequence(SEQUENCE *S);
void __cdecl XMI_update_volume(SEQUENCE *S);
MDI_DRIVER * __cdecl AIL_API_install_MDI_INI(void);
SEQUENCE * __cdecl AIL_API_allocate_sequence_handle(MDI_DRIVER *mdi);
MDI_DRIVER * __cdecl AIL_API_install_MDI_driver_file(char *filename, void *IO);
void __cdecl XMI_destroy_MDI_driver(MDI_DRIVER *mdi);
void __cdecl AIL_API_sequence_position(SEQUENCE *S, long *beat_out, long *measure_out);
void __cdecl AIL_API_resume_sequence(SEQUENCE *S);
void __cdecl AIL_API_send_channel_voice_message(MDI_DRIVER *mdi, SEQUENCE *S, long status, long d1, long d2);
void __cdecl XMI_flush_channel_notes(SEQUENCE *S, long channel);
void __cdecl XMI_flush_note_queue(SEQUENCE *S);
void __cdecl XMI_init_sequence_state(SEQUENCE *S);
void __cdecl AIL_API_stop_sequence(SEQUENCE *S);
void __cdecl AIL_API_send_sysex_message(MDI_DRIVER *mdi, unsigned char *buffer);
void AILXMIDI_start(void);
void __cdecl AIL_API_set_sequence_volume(SEQUENCE *S, long volume, long milliseconds);
void __cdecl AIL_API_map_sequence_channel(SEQUENCE *S, int seq_channel, int new_channel);
void __cdecl XMI_MIDI_message(MDI_DRIVER *mdi, long status, long d1, long d2);
long __cdecl XMI_read_log(ControllerLog *log, long status, long num);
void __cdecl XMI_write_log(ControllerLog *log, long status, long d1, long d2);
void __cdecl XMI_refresh_channel(SEQUENCE *S, long channel);
void __cdecl AIL_API_set_GTL_filename_prefix(const char *prefix);
void __cdecl AIL_API_branch_index(SEQUENCE *S, long id);
void __cdecl AIL_API_set_sequence_tempo(SEQUENCE *S, long tempo, long milliseconds);
long __cdecl XMI_attempt_MDI_detection(MDI_DRIVER *mdi, IO_PARMS *io);
long __cdecl AIL_API_lock_channel(MDI_DRIVER *mdi);
void __cdecl AIL_API_release_channel(MDI_DRIVER *mdi, long number);
void AILXMIDI_end(void);

#endif
