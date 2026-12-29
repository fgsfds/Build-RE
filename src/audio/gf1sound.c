/* Gravis sound effects. See SOURCE.md for the driver ABI. */
#include "gf1abi.h"
#include "gf1sys.h"
#include "gf1lock.h"

#define ENTER() do { save_flags(); gf1_enter1(); } while (0)
#define LEAVE() do { gf1_leave(); restore_flags(); } while (0)
#define SELECT(r) outp(gf1_register_select, (r))
#define WRITE(r, x) do { SELECT(r); outp(gf1_data_high, (x)); } while (0)
#define LATCH(r, x) do { WRITE(r, x); gf1_delay(); outp(gf1_data_high, (x)); } while (0)

extern unsigned char sound_init_data, vol_table[128];
extern unsigned short gf1_freq_divisor[19];
int gf1_allocate_voice(unsigned long, void (*)(int));
void gf1_free_voice(int);
void gf1_set_addr_regs(int, unsigned long, int, int);
unsigned inpw(unsigned);
/* Reserve the I/O register across the byte read in the status query. */
#pragma aux inp modify exact [eax edx];

struct sound_voice {
    unsigned char state, control;
};

#pragma pack(1)
struct sound_sample {
    unsigned long address, loop_start, loop_end;
    unsigned char mode;
};
#pragma pack()

/* The hardware count is set to 14..32. An allocated voice is in that
 * range of active slots, with state 1 during setup and 2 after start.
 * The driver's public operations require a valid voice index. */
static struct sound_voice sound_voice_status[32];
static long vrperiod;
long freq_divisor;
/* Volume ramp periods in driver units, indexed by active voices - 14. */
static long pertab[19] = {
    1857536, 1990144, 2122752, 2255872, 2388480, 2521088, 2653696,
    2786304, 2918912, 3051520, 3184640, 3317248, 3449856, 3582464,
    3715072, 3847680, 3980800, 4113408, 4246016
};

int sound_init(void)
{
    unsigned short i;
    struct sound_voice *v;

    sound_init_data = 1;
    for (i = 0, v = sound_voice_status; i < gf1_voices; ++i, ++v) {
        v->state = 0;
        v->control = 3;
    }
    vrperiod = pertab[gf1_voices - 14];
    freq_divisor = gf1_freq_divisor[gf1_voices - 14];
    return 0;
}

static void set_pan(unsigned short voice, unsigned short balance)
{
    ENTER();
    outp(gf1_page_register, voice);
    WRITE(12, balance);
    LEAVE();
}

static void set_vol(unsigned short voice, short target, long duration)
{
    short current;
    unsigned short step, control;
    int scale;
    long distance;

    /* The signed 16-bit target is compared against unsigned limits.
     * A volume comes from the 128-entry curve or the fixed stop level. */
    if (target < 5U)
        target = 5;
    if (target > 251U)
        target = 251;
    ENTER();
    outp(gf1_page_register, voice);
    LATCH(13, 3);
    SELECT(0x89);
    current = (unsigned short)inpw(gf1_data_low) >> 8;
    SELECT(6);
    if (!duration) {
fast:
        outp(gf1_data_high, 56);
    } else {
        /* The largest period times a byte difference fits a signed long.
         * Scale down by eight until the step fits, keeping the last
         * nonzero step if all four hardware scales are exhausted. */
        distance = vrperiod * (target - current);
        if (distance < 0)
            distance = -distance;
        if (!distance)
            goto fast;
        step = 0;
        for (scale = 3; scale >= 0; --scale) {
            if (distance >= duration) {
                step = (long)((unsigned long)distance + duration - 1) / duration;
                if (step <= 24)
                    break;
            }
            distance >>= 3;
        }
        if (!step)
            goto fast;
        outp(gf1_data_high, (unsigned short)((unsigned)scale << 6) | step);
    }
    if (target < current) {
        control = 64;
        SELECT(7);
    } else if (target > current) {
        control = 0;
        SELECT(8);
    }
    if (target != current) {
        outp(gf1_data_high, target);
        LATCH(13, control);
    }
    LEAVE();
}

/* Volume indices are 0..127. The inner port helper holds a nested lock. */
void gf1_sound_volume(unsigned short voice, int volume, long duration)
{
    struct sound_voice *v = &sound_voice_status[voice];

    ENTER();
    if (v->state & 3)
        set_vol(voice, vol_table[volume], duration);
    LEAVE();
}

void gf1_sound_pan(unsigned short voice, unsigned short pan)
{
    struct sound_voice *v = &sound_voice_status[voice];

    ENTER();
    if (v->state & 3)
        set_pan(voice, pan >> 3);
    LEAVE();
}

void gf1_sound_frequency(unsigned short voice, unsigned long frequency)
{
    struct sound_voice *v = &sound_voice_status[voice];
    unsigned short fc;

    ENTER();
    if (v->state & 3) {
        fc = (unsigned short)(((frequency << 9) + (freq_divisor >> 1)) / freq_divisor) << 1;
        outp(gf1_page_register, voice);
        SELECT(1);
        outpw(gf1_data_low, fc);
    }
    LEAVE();
}

void gf1_sound_stop(int voice)
{
    struct sound_voice *v = &sound_voice_status[voice];

    ENTER();
    if (v->state & 3) {
        set_vol(voice, 5, 0);
        v->control |= 3;
        LATCH(0, v->control);
        v->state = 0;
        gf1_free_voice(voice);
    }
    LEAVE();
}

/* Identity constraints on byte intermediates, with no emitted body. */
unsigned char in_dh(unsigned char);
#pragma aux in_dh = parm nomemory [dh] value [dh] modify exact [];
unsigned char in_bh(unsigned char);
#pragma aux in_bh = parm nomemory [bh] value [bh] modify exact [];
unsigned char in_dl(unsigned char);
#pragma aux in_dl = parm nomemory [dl] value [dl] modify exact [];

void gf1_sound_mode(int voice, struct sound_sample *sample, unsigned char mode)
{
    struct sound_voice *v = &sound_voice_status[voice];
    unsigned long address, start, end;

    ENTER();
    if (v->state & 3) {
        outp(gf1_page_register, voice);
        switch (mode & 3) {
        case 0:
            v->control &= 0xb7;
            break;
        case 1:
            v->control = in_bh(in_dh(v->control & 0xb7)) | 8;
            break;
        case 2:
            v->control |= 24;
            break;
        }
        if (mode & 8)
            v->control |= 64;
        address = sample->address;
        if (!(mode & 4))
            address = convert_to_16bit(address);
        /* The hardware uses inclusive endpoints. Keep the original
         * unsigned arithmetic for reversed and zero offsets. */
        end = address + sample->loop_end - 1;
        start = sample->loop_start;
        start += address;
        --start;
        gf1_set_addr_regs(voice, start, 3, 2);
        gf1_set_addr_regs(voice, end, 5, 4);
        v->control = in_dl(v->control) & 0xfc;
        LATCH(0, v->control);
    }
    LEAVE();
}

int gf1_sound_playing(int voice)
{
    struct sound_voice *v = &sound_voice_status[voice];
    int state;

    ENTER();
    if (v->state & 3) {
        outp(gf1_page_register, voice);
        SELECT(0x80);
        state = 1;
        if (!(inp(gf1_data_high) & 3))
            state = 3;
    } else {
        state = 0;
    }
    LEAVE();
    return state;
}

int gf1_sound_start(unsigned short priority, struct sound_sample *sample,
                    short volume, long duration, unsigned short pan, unsigned long frequency)
{
    int voice;
    struct sound_voice *v;
    unsigned long address;

    ENTER();
    voice = gf1_allocate_voice(priority, gf1_sound_stop);
    if (voice == NO_MORE_VOICES) {
        LEAVE();
        return voice;
    }
    v = &sound_voice_status[voice];
    v->state = 1;
    gf1_sound_frequency(voice, frequency);
    address = sample->address;
    if (sample->mode & 4)
        v->control = 0;
    else {
        address = convert_to_16bit(address);
        v->control = 4;
    }
    if (sample->mode & 8)
        address += sample->loop_end;
    gf1_set_addr_regs(voice, address, 11, 10);
    gf1_sound_pan(voice, pan);
    gf1_sound_mode(voice, sample, sample->mode);
    gf1_sound_volume(voice, volume, duration);
    v->state = 2;
    LEAVE();
    return voice;
}
