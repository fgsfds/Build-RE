/* Offline Miles trace test. The sample and XMIDI services are real.
 * No interrupts, hardware drivers or application files are needed. */
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include "ailss.h"
#include "ailxmidi.h"

#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

extern void AILDEBUG_start(void);
extern void AILDEBUG_end(void);
extern void __cdecl AIL_startup(void);
extern void __cdecl AIL_shutdown(void);
extern void __cdecl AIL_init_sample(SAMPLE *);
extern void __cdecl AIL_load_sample_buffer(SAMPLE *, unsigned, void *, unsigned long);
extern unsigned long __cdecl AIL_sample_status(SAMPLE *);
extern long __cdecl AIL_sample_volume(SAMPLE *);
extern int __cdecl AIL_set_preference(unsigned long, int);
extern void __cdecl AIL_sequence_position(SEQUENCE *, long *, long *);

/* Storage normally supplied by other Miles modules. */
int AIL_preference[32];
char AIL_error[256];
unsigned char GTL_prefix[128], pan_graph[128], VDI[12];
int locked, entry, i, n, sequence_done, q, t, channel, status, type, len;
int flags, cnt, current;
void *ptr, *S, *dig;

static SAMPLE sample;
static DIG_DRIVER digital;
static MDI_DRIVER midi;
static SEQUENCE sequence;
static AIL_INI ini;
static TimerCallback tick;
static int in_background, depth, starts, stops, timer_phase, plays, rebuilds;
static unsigned locks, ranges;
static void *regions[8];

void __cdecl VMM_lock_range(void *first, void *last) {
    CHECK(first == (void *)AILDEBUG_start && last == (void *)AILDEBUG_end);
    CHECK(!ranges);
    ranges++;
}

void __cdecl VMM_unlock_range(void *first, void *last) {
    CHECK(first == (void *)AILDEBUG_start && last == (void *)AILDEBUG_end);
    CHECK(ranges == 1);
    ranges--;
}

void __cdecl VMM_lock(void *address, unsigned long size) {
    unsigned j;
    CHECK(locks < 8 && address && size == 4);
    for (j = 0; j < locks; j++)
        CHECK(regions[j] != address);
    regions[locks++] = address;
}

void __cdecl AIL_API_lock(void) { CHECK(!depth); depth++; }
void __cdecl AIL_API_unlock(void) { CHECK(depth == 1); depth--; }
long __cdecl AIL_API_background(void) { return in_background; }

int __cdecl AIL_API_startup(void) {
    CHECK(locks == 8 && ranges == 1 && starts == stops);
    starts++;
    return 1;
}

void __cdecl AIL_API_shutdown(void) {
    CHECK(!depth && starts == stops + 1);
    stops++;
}

int __cdecl AIL_API_register_timer(TimerCallback callback) {
    CHECK(timer_phase == 0 && callback);
    tick = callback;
    timer_phase++;
    return 17;
}

void __cdecl AIL_API_set_timer_frequency(int timer, unsigned long hertz) {
    CHECK(timer == 17 && timer_phase == 1 && hertz == 100);
    timer_phase++;
}

void __cdecl AIL_API_start_timer(int timer) {
    CHECK(timer == 17 && timer_phase == 2);
    timer_phase++;
}

/* Re-enter a traced API while the preference wrapper is active. */
int __cdecl AIL_API_set_preference(unsigned long number, int value) {
    int previous;
    CHECK(number == 5 && AIL_sample_status(&sample) == 2);
    previous = AIL_preference[number];
    AIL_preference[number] = value;
    return previous;
}

void __cdecl SS_build_amplitude_tables(SAMPLE *s) {
    CHECK(s == &sample);
    rebuilds++;
}

long __cdecl AIL_API_call_driver(void *driver, long fn, void *in, void *out) {
    VDI_CALL *args = in;
    CHECK(driver == &digital && fn == 0x401 && args && !out);
    CHECK(args->CX == 22050 && args->DX == 3);
    plays++;
    return 1;
}

int __cdecl AIL_API_read_INI(AIL_INI *settings, char *path) {
    CHECK(settings == &ini);
    if (!strcmp(path, "MISSING.INI"))
        return 0;
    CHECK(!strcmp(path, "DIG.INI"));
    strcpy(settings->driver_name, "TEST.DIG");
    strcpy(settings->device_name, "Offline");
    settings->IO.IO = 0x220;
    settings->IO.IRQ = 5;
    settings->IO.DMA_8_bit = 1;
    settings->IO.DMA_16_bit = -1;
    return 1;
}

/* An unexpected device or file service must fail the test. */
static void reject_free(void *address) { exit(2); }
void (*MEM_free)(void *);
void * __cdecl FILE_read(char *name, void *dest) { exit(2); return 0; }
unsigned long __cdecl FILE_size(char *name) { exit(2); return 0; }
void __cdecl MEM_free_lock(void *p, unsigned long size) { exit(2); }
void __cdecl MEM_free_DOS(void *p, unsigned long seg, unsigned long sel) { exit(2); }
void __cdecl VMM_unlock(void *address, unsigned long size) { exit(2); }
void __cdecl AILSSA_DMA_copy(DIG_DRIVER *d, int which) { exit(2); }
void __cdecl AILSSA_flush_buffer(DIG_DRIVER *d) { exit(2); }
void __cdecl AILSSA_VMM_lock(void) { exit(2); }
DIG_DRIVER * __cdecl SS_construct_DIG_driver(void *d, void *io) { exit(2); return 0; }
MDI_DRIVER * __cdecl XMI_construct_MDI_driver(void *d, void *io) { exit(2); return 0; }
void __cdecl XMI_send_channel_voice_message(SEQUENCE *seq, long st, long x, long y, long f) {
    exit(2);
}

#define UNUSED(name, args) void __cdecl AIL_API_##name args { exit(2); }
#define UNUSED_VALUE(type, name, args) type __cdecl AIL_API_##name args { exit(2); return 0; }

UNUSED_VALUE(SAMPLE *, allocate_file_sample, (DIG_DRIVER *d, void *image, int block))
UNUSED_VALUE(void *, create_wave_synthesizer, (DIG_DRIVER *d, MDI_DRIVER *m, void *lib, int voices))
UNUSED(delay, (long intervals))
UNUSED(destroy_wave_synthesizer, (void *synth))
UNUSED_VALUE(int, disable_interrupts, (void))
UNUSED_VALUE(IO_PARMS *, get_IO_environment, (void *driver))
UNUSED_VALUE(unsigned, get_real_vect, (unsigned vector))
UNUSED_VALUE(int, init_sequence, (SEQUENCE *seq, void *image, int number))
UNUSED_VALUE(void *, install_driver, (void *image, unsigned long size))
UNUSED_VALUE(long, install_timbre, (MDI_DRIVER *m, long bank, long patch))
UNUSED_VALUE(unsigned, interrupt_divisor, (void))
UNUSED_VALUE(long, minimum_sample_buffer_size, (DIG_DRIVER *d, long rate, long format))
UNUSED_VALUE(EOS_CB, register_EOF_callback, (SAMPLE *s, EOS_CB cb))
UNUSED(release_all_timers, (void))
UNUSED(release_timer_handle, (long timer))
UNUSED(restore_USE16_ISR, (int irq))
UNUSED(restore_interrupts, (int saved))
UNUSED(set_USE16_ISR, (int irq, unsigned rm, unsigned pm))
UNUSED(set_real_vect, (unsigned vector, unsigned handler))
UNUSED_VALUE(int, set_sample_file, (SAMPLE *s, void *image, int block))
UNUSED(set_timer_divisor, (int timer, unsigned value))
UNUSED(set_timer_period, (int timer, unsigned value))
UNUSED_VALUE(unsigned, set_timer_user, (int timer, unsigned value))
UNUSED(start_all_timers, (void))
UNUSED(stop_all_timers, (void))
UNUSED(stop_timer, (int timer))
UNUSED(uninstall_driver, (void *d))

static void check_refill(void) {
    static unsigned char first[16], second[32];
    sample.driver = &digital;
    digital.drvr = &digital;
    digital.DMA_rate = 22050;
    digital.hw_format = 3;
    AIL_preference[5] = 67;
    AIL_init_sample(&sample);
    CHECK(rebuilds == 1 && sample.volume == 67 && sample.status == 2);

    AIL_load_sample_buffer(0, 0, first, sizeof(first));
    AIL_load_sample_buffer(&sample, 1, 0, 0);
    CHECK(!plays && sample.done[1] == 1 && sample.status == 2);
    sample.pos[0] = 12;
    AIL_load_sample_buffer(&sample, 0, first, sizeof(first));
    CHECK(plays == 1 && digital.playing && sample.status == 4);
    CHECK(sample.start[0] == first && sample.len[0] == 16 && !sample.pos[0]);
    AIL_load_sample_buffer(&sample, 1, second, sizeof(second));
    CHECK(plays == 1 && !sample.done[1] && sample.start[1] == second);
    sample.status = 2;
    AIL_load_sample_buffer(&sample, 0, first, sizeof(first));
    CHECK(plays == 1 && sample.status == 4);
}

static void record_trace(void) {
    long beat, measure;
    unsigned j;
    CHECK(!putenv("AIL_DEBUG=TRACE.LOG") && !putenv("AIL_SYS_DEBUG=1"));
    AIL_startup();
    CHECK(timer_phase == 3 && starts == 2);
    for (j = 0; j < 360123; j++)
        tick();

    AIL_init_sample(&sample);
    CHECK(AIL_set_preference(5, 70) == 67 && AIL_preference[5] == 70);
    in_background = 1;
    CHECK(AIL_sample_volume(&sample) == 67);
    in_background = 0;
    CHECK(AIL_read_INI(&ini, "DIG.INI") == 1);
    CHECK(AIL_read_INI(&ini, "MISSING.INI") == 0);
    sequence.driver = &midi;
    sequence.beat_count = 3;
    sequence.measure_count = 5;
    AIL_sequence_position(&sequence, &beat, &measure);
    CHECK(beat == 3 && measure == 5 && !midi.lock_count);
    AIL_shutdown();
    CHECK(stops == 2 && !depth);
}

static void check_trace(void) {
    static char log[2048];
    FILE *f = fopen("TRACE.LOG", "rt");
    unsigned bytes;
    CHECK(f);
    bytes = fread(log, 1, sizeof(log) - 1, f);
    CHECK(bytes && feof(f) && !fclose(f));
    log[bytes] = 0;
    CHECK(strstr(log, "AIL V3.02\nStart time: "));
    CHECK(strstr(log, "[00:00:00.00] AIL_startup()\n"));
    CHECK(strstr(log, "[01:00:01.23] AIL_init_sample("));
    CHECK(strstr(log, "AIL_set_preference(5,70)\n              \xfa" "AIL_sample_status("));
    CHECK(strstr(log, "              \xfa" "Result = 2\n              Result = 67\n"));
    CHECK(!strstr(log, "AIL_sample_volume"));
    CHECK(strstr(log, ",DIG.INI)\n              Driver = TEST.DIG\n              Device = Offline\n"));
    CHECK(strstr(log, "IO     = 220\n              IRQ    = 5\n"));
    CHECK(strstr(log, "DMA_8  = 1\n              DMA_16 = -1\n"));
    CHECK(strstr(log, ",MISSING.INI)\n              Result = 0\n"));
    CHECK(strstr(log, "Result = 6:4\n[01:00:01.23] AIL_shutdown()\n"));
}

int main(void) {
    MEM_free = reject_free;
    AIL_startup();
    CHECK(starts == 1 && !tick);
    check_refill();
    AIL_shutdown();
    record_trace();
    check_trace();
    AILDEBUG_end();
    CHECK(!ranges && locks == 8);
    puts("Miles tracing, sample buffers and sequence position passed");
    return 0;
}
