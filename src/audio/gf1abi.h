/* Gravis GF1 interface used by the Apogee drivers in Deer 1.06.
 * Only fields accessed here are named. Fields outside the recovered
 * interface stay opaque. The patch structures belong to the packed GUS
 * modules. This interface is independent of the vendor SDK header.
 */
#ifndef DEER_GF1_ABI_H
#define DEER_GF1_ABI_H

struct gf1_dma_buff {
    void *vptr;
    unsigned long paddr;
};

struct load_os {
    unsigned short voices;
    unsigned short base;
    unsigned char forced_gf1_irq, midi_irq;
    unsigned char dma2, dma1;
};

#pragma pack(1)
struct patch {
    short nlayers;
    struct wave_struct *layer[4];
    short waves[4];
    unsigned short detune;
};
typedef char patch_size[sizeof(struct patch) == 28 ? 1 : -1];

struct wave_struct {
    unsigned long loop_start, loop_end;
    long low_note, high_note, root_note;
    unsigned long address;
    unsigned short scale_frequency, sample_rate, scale_factor;
    unsigned short start_low, start_high, loop_start_low, loop_start_high;
    unsigned short loop_end_low, loop_end_high, end_low, end_high, rate;
    unsigned long size;
    unsigned char fractions, balance;
    unsigned char envelope_rate[6], envelope_offset[6];
    unsigned char tremolo_sweep, tremolo_rate, tremolo_depth;
    unsigned char vibrato_sweep, vibrato_rate, vibrato_depth, modes;
};
typedef char wave_record_size[sizeof(struct wave_struct) == 73 ? 1 : -1];

struct patchinfo {
    struct {
        char id[12];
        unsigned char prefix[73];
        unsigned short wave_forms;
        unsigned char reserved[42];
    } header;
    struct {
        unsigned char prefix[22], layers, reserved[40];
    } instrument;
};
#pragma pack()

enum {
    OK = 0, PATCH_LOAD_8_BIT = 1,
    DIG_DONE = 0, DIG_MORE_DATA = 1,
    NO_MORE_VOICES = -1,
    TYPE_8BIT = 1, TYPE_INVERT_MSB = 4, TYPE_STEREO = 8
};

typedef int (*gf1_callback)(int, int, unsigned char **, unsigned long *);

char *gf1_error_str(int);
int GetUltraCfg(struct load_os *);
int gf1_load_os(struct load_os *);
int gf1_unload_os(void);
unsigned long gf1_mem_avail(void);
unsigned long gf1_malloc(unsigned long);
void gf1_free(unsigned long);

int gf1_get_patch_info(char *, struct patchinfo *);
int gf1_load_patch(char *, struct patchinfo *, struct patch *, struct gf1_dma_buff *,
                   unsigned short, unsigned char *, int);
void gf1_unload_patch(struct patch *);
void gf1_midi_change_program(struct patch *, int);
void gf1_midi_note_on(struct patch *, int, int, int, int);
void gf1_midi_note_off(int, int);
void gf1_midi_parameter(int, int, int);
void gf1_midi_pitch_bend(int, int, int);
void gf1_midi_synth_volume(int, int);

int gf1_play_digital(int, unsigned char *, unsigned long, unsigned long,
                     unsigned short, unsigned short, unsigned short, unsigned char,
                     struct gf1_dma_buff *, gf1_callback);
void gf1_stop_digital(int);
void gf1_dig_set_freq(int, unsigned long);
void gf1_dig_set_pan(unsigned short, unsigned short);
void gf1_dig_set_vol(unsigned short, unsigned short);

#endif
