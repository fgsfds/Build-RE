/* Offline checks for the AIL driver. No driver image, file or device access. */
#include <stdlib.h>
#include <string.h>
#include "ailxmidi.h"

extern int puts(const char *);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

unsigned char GTL_prefix[128];
int AIL_preference[32];
char AIL_error[256];
int locked, entry, i, n, sequence_done, q, t, channel, status, type, len;
void *ptr, *S;

static AIL_DRIVER driver;
static VDI_HDR header;
static DriverBuffers buffers;
static MDI_DRIVER mdi;
static SEQUENCE seq[2];
static unsigned depth, ranges, locks, unlocks, flushes, sent;
static short flushed;
static struct { long status, first, second; } call[16];

static void *regions[13];

static void init_regions(void) {
    regions[0] = GTL_prefix;
    regions[1] = &entry;
    regions[2] = &S;
    regions[3] = &i;
    regions[4] = &n;
    regions[5] = &sequence_done;
    regions[6] = &q;
    regions[7] = &t;
    regions[8] = &channel;
    regions[9] = &status;
    regions[10] = &type;
    regions[11] = &len;
    regions[12] = &ptr;
}

#define REGIONS (sizeof(regions) / sizeof(regions[0]))

void __cdecl VMM_lock_range(void *first, void *last) {
    CHECK(first == (void *)AILXMIDI_start && last == (void *)AILXMIDI_end);
    CHECK(!ranges && !locked);
    ranges++;
}

void __cdecl VMM_unlock_range(void *first, void *last) {
    CHECK(first == (void *)AILXMIDI_start && last == (void *)AILXMIDI_end);
    CHECK(ranges == 1 && locked);
    ranges--;
}

void __cdecl VMM_lock(void *p, unsigned long size) {
    CHECK(locks < REGIONS && p == regions[locks]);
    CHECK(size == (locks ? 4 : 128));
    locks++;
}

void __cdecl VMM_unlock(void *p, unsigned long size) {
    CHECK(unlocks < REGIONS && p == regions[unlocks]);
    CHECK(size == (unlocks ? 4 : 128));
    unlocks++;
}

long __cdecl AIL_call_driver(void *drvr, long fn, void *in, void *out) {
    CHECK(drvr == &driver && !out);
    if (fn == 0x304) {
        CHECK(!in && header.IO.IRQ == 5 && header.IO.IO_reserved[3] == 42);
        return 17;
    }
    CHECK(fn == 0x502 && in);
    flushed = ((VDI_CALL *)in)->CX;
    CHECK(flushed == mdi.msg_cnt);
    flushes++;
    return 0;
}

void __cdecl XMI_send_channel_voice_message(SEQUENCE *s, long st, long a, long b, long flag) {
    CHECK(s == seq && !flag && sent < 16);
    call[sent].status = st;
    call[sent].first = a;
    call[sent++].second = b;
}

void __cdecl AIL_lock(void) { CHECK(!depth); depth++; }
void __cdecl AIL_unlock(void) { CHECK(depth); depth--; }

/* Reject any attempt to reach the host services outside these tests. */
static void unexpected_free(void *p) { exit(2); }
void (*MEM_free)(void *);
void __cdecl AIL_uninstall_driver(void *d) { exit(2); }
void __cdecl AIL_stop_sequence(SEQUENCE *s) { exit(2); }
void * __cdecl AIL_install_driver(void *image, unsigned long size) { exit(2); return 0; }
MDI_DRIVER * __cdecl XMI_construct_MDI_driver(void *d, void *io) { exit(2); return 0; }
int __cdecl AIL_read_INI(AIL_INI *ini, char *name) { exit(2); return 0; }
MDI_DRIVER * __cdecl AIL_install_MDI_driver_file(char *name, void *io) { exit(2); return 0; }
void * __cdecl FILE_read(char *name, void *dest) { exit(2); return 0; }
unsigned long __cdecl FILE_size(char *name) { exit(2); return 0; }
void __cdecl AIL_end_sequence(SEQUENCE *s) { exit(2); }
void __cdecl AIL_release_timer_handle(long timer) { exit(2); }
void __cdecl MEM_free_lock(void *p, unsigned long size) { exit(2); }
long __cdecl AIL_lock_channel(MDI_DRIVER *d) { exit(2); return 0; }
long __cdecl AIL_background(void) { exit(2); return 0; }
void __cdecl AIL_delay(long count) { exit(2); }
void __cdecl AIL_release_channel(MDI_DRIVER *d, long ch) { exit(2); }

static void check_driver(void) {
    IO_PARMS io = {0, 5, 0, 0, {0, 0, 0, 42}};
    MEM_free = unexpected_free;
    driver.VHDR = &header;
    mdi.drvr = &driver;
    mdi.dst = &buffers;
    mdi.sequences = seq;
    mdi.n_sequences = 2;
    seq[0].driver = seq[1].driver = &mdi;
    seq[0].status = 1;
    seq[1].status = 4;
    CHECK(XMI_attempt_MDI_detection(&mdi, &io) == 17);
    CHECK(!memcmp(&io, &header.IO, sizeof(io)));
    CHECK(AIL_API_allocate_sequence_handle(&mdi) == seq && !depth);
    CHECK(seq[0].status == 2 && seq[0].note_chan[31] == -1);
    CHECK(!AIL_API_allocate_sequence_handle(&mdi) && !depth);
    CHECK(!strcmp(AIL_error, "Out of sequence handles\n"));
    CHECK(AIL_API_active_sequence_count(&mdi) == 1);
    seq[1].status = 1;

    AIL_API_set_GTL_filename_prefix("D:\\DIR.NAME\\BANK.GTL");
    CHECK(!strcmp((char *)GTL_prefix, "D:\\DIR.NAME\\BANK"));
    AIL_API_set_GTL_filename_prefix("D:\\DIR.NAME\\");
    CHECK(!strcmp((char *)GTL_prefix, "D:\\DIR.NAME"));
    AIL_API_set_GTL_filename_prefix("D:\\DIR.NAME\\BANK");
    CHECK(!strcmp((char *)GTL_prefix, "D:\\DIR.NAME\\BANK"));
}

static void check_position(void) {
    static unsigned char numbers[] = {0, 0x81, 1, 255, 255, 255, 255, 3};
    static unsigned char storage[32];
    static struct {
        unsigned char hdr[8];
        short count;
        SequenceBranch branch[2];
    } table;
    unsigned char *p = numbers;
    CHECK(XMI_read_VLN(&p) == 0 && p == numbers + 1);
    CHECK(XMI_read_VLN(&p) == 129 && p == numbers + 3);
    CHECK(XMI_read_VLN(&p) == 0xfffffff && p == numbers + 7);
    CHECK(XMI_read_VLN(&p) == 3 && p == numbers + 8);
    table.count = 2;
    table.branch[0].id = 11;
    table.branch[0].offset = 5;
    table.branch[1].id = 22;
    table.branch[1].offset = 14;
    seq->RBRN = (unsigned char *)&table;
    seq->EVNT = storage;
    seq->interval_count = 77;
    seq->for_count[3] = 9;
    AIL_API_branch_index(seq, 33);
    CHECK(!seq->cursor && seq->interval_count == 77);
    AIL_preference[14] = 1;
    AIL_API_branch_index(seq, 22);
    CHECK(seq->cursor == storage + 22 && !seq->interval_count && seq->for_count[3] == 9);
    AIL_preference[14] = 0;
    AIL_API_branch_index(seq, 11);
    CHECK(seq->cursor == storage + 13 && seq->for_count[3] == -1);
    seq->tempo_percent = 100;
    seq->tempo_accum = 13;
    AIL_API_set_sequence_tempo(seq, 120, 500);
    CHECK(seq->tempo_target == 120 && seq->tempo_period == 25000);
    CHECK(!seq->tempo_accum && AIL_API_sequence_tempo(seq) == 100);
    AIL_API_set_sequence_tempo(seq, 90, 0);
    AIL_API_set_sequence_tempo(seq, 90, 10);
    CHECK(AIL_API_sequence_tempo(seq) == 90 && !mdi.lock_count);
}

static void check_log(void) {
    static unsigned char controls[] = {110, 111, 112, 114, 115, 119, 1, 7, 10, 11, 64, 91, 93, 6};
    static unsigned char order[] = {114, 0, 0, 111, 112, 1, 7, 10, 11, 64, 91, 93, 6};
    unsigned k;
    XMI_refresh_channel(seq, 15);
    CHECK(!sent);
    for (k = 0; k < sizeof(controls); k++) {
        XMI_write_log(&seq->shadow, 0xbf, controls[k], k + 0x101);
    }
    for (k = 0; k < sizeof(controls); k++) {
        CHECK(AIL_API_controller_value(seq, 16, controls[k]) == k + 1);
        CHECK(AIL_API_controller_value(seq, 1, controls[k]) == -1);
    }
    XMI_write_log(&seq->shadow, 0xbf, 97, 1);
    CHECK(XMI_read_log(&seq->shadow, 0xbf, 97) == -1);
    XMI_write_log(&seq->shadow, 0xcf, 0x105, 0);
    XMI_write_log(&seq->shadow, 0xef, 3, 5);
    CHECK(XMI_read_log(&seq->shadow, 0xcf, 0) == 5);
    CHECK(XMI_read_log(&seq->shadow, 0xef, 0) == 643);
    XMI_refresh_channel(seq, 15);
    CHECK(sent == sizeof(order));
    CHECK(call[1].status == 0xcf && call[1].first == 5 && !call[1].second);
    CHECK(call[2].status == 0xef && call[2].first == 3 && call[2].second == 5);
    for (k = 0; k < sent; k++) {
        if (!order[k]) continue;
        CHECK(call[k].status == 0xbf && call[k].first == order[k]);
        CHECK(call[k].second == AIL_API_controller_value(seq, 16, order[k]));
    }
    sent = 0;
}

static void check_queue(void) {
    unsigned k;
    for (k = 0; k < 170; k++) XMI_MIDI_message(&mdi, 0xb0, 7, k);
    CHECK(!flushes && mdi.msg_cnt == 170 && mdi.msg_size == 510);
    XMI_MIDI_message(&mdi, 0xc0, 0x107, 3);
    CHECK(!flushes && mdi.msg_size == 512);
    CHECK(buffers.messages[510] == 0xc0 && buffers.messages[511] == 7);
    XMI_MIDI_message(&mdi, 0xb4, 0x140, 0x100);
    CHECK(flushes == 1 && flushed == 171 && mdi.msg_cnt == 1 && mdi.msg_size == 3);
    CHECK(buffers.messages[0] == 0xb4 && buffers.messages[1] == 64 && !buffers.messages[2]);
    XMI_flush_buffer(&mdi);
    XMI_flush_buffer(&mdi);
    CHECK(flushes == 2 && flushed == 1 && !mdi.msg_size && !mdi.msg_cnt);
}

static void check_channels(void) {
    int k;
    for (k = 1; k <= 8; k++) mdi.active_notes[k] = 7;
    mdi.active_notes[8] = 0;
    mdi.chan_state[8] = 2;
    mdi.active_notes[6] = mdi.active_notes[5] = 1;
    mdi.user[6] = seq;
    seq->shadow.volume[6] = 42;
    CHECK(AIL_API_lock_channel(&mdi) == 7);
    CHECK(mdi.prior_user[6] == seq && mdi.chan_state[6] == 1 && !mdi.chan_owner[6]);
    CHECK(mdi.msg_size == 3 && buffers.messages[0] == 0xb6 && !sent);
    AIL_API_map_sequence_channel(seq, 16, 7);
    CHECK(AIL_API_true_sequence_channel(seq, 16) == 7 && mdi.chan_owner[6] == seq);
    CHECK(AIL_API_true_sequence_channel(seq, 1) == 1 && seq->shadow.program[0] == -1);
    mdi.user[6] = 0;
    AIL_API_release_channel(&mdi, 7);
    CHECK(!mdi.chan_state[6] && mdi.user[6] == seq && mdi.msg_size == 6);
    CHECK(sent == 1 && call[0].status == 0xb6 && call[0].first == 7 && call[0].second == 42);
    AIL_API_release_channel(&mdi, 7);
    CHECK(sent == 1 && mdi.msg_size == 6);
    for (k = 1; k < 8; k++) mdi.chan_state[k] = 1;
    CHECK(AIL_API_lock_channel(&mdi) == 9 && mdi.prior_state[8] == 2);
    CHECK(!AIL_API_lock_channel(&mdi) && !mdi.lock_count);
    AIL_API_release_channel(&mdi, 9);
    CHECK(mdi.chan_state[8] == 2 && !mdi.lock_count && mdi.msg_cnt == 4);
    XMI_flush_buffer(&mdi);
    CHECK(flushes == 3 && flushed == 4);
}

int main(void) {
    init_regions();
    AILXMIDI_start();
    AILXMIDI_start();
    CHECK(locked && ranges == 1 && locks == REGIONS);
    check_driver();
    check_position();
    check_log();
    check_queue();
    check_channels();
    AILXMIDI_end();
    AILXMIDI_end();
    CHECK(!locked && !ranges && unlocks == REGIONS);
    puts("XMIDI controller and driver state passed");
    return 0;
}
