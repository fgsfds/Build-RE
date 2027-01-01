/* Gravis GF1PATCH from Deer 1.06 AUDIO_WF.LIB.
 * The loader's layer limit and waveform cursor use the frame in gf1frame.asm. */
#include "gf1drv.h"
#include "gf1abi.h"

extern short gf1_status;
int os_file_open(const char *);
int os_file_close(int);
unsigned os_file_read(int, void *, unsigned short);
int strncmp(const char *, const char *, unsigned);
int strcmp(const char *, const char *);
void gf1_midi_silence_patch_notes(struct patch *);
void gf1_midi_patch_removed(struct patch *);

/* Keep the negated DOS error in EAX until the 16-bit store. */
int file_error(int);
#pragma aux file_error = parm nomemory [eax] value [eax] modify exact [];

int gf1_get_patch_info(char *path, struct patchinfo *info)
{
    int handle;

    handle = os_file_open(path);
    if (handle < 0) {
        gf1_status = file_error(-handle);
        return 16;
    }
    /* The original checks this sentinel even after the negative case. */
    if (handle == -1)
        return 17;
    if ((unsigned short)os_file_read(handle, &info->header, sizeof(info->header))
            != sizeof(info->header)) {
        os_file_close(handle);
        return 14;
    }
    if (strncmp(info->header.id, "GF1PATCH110", 8)) {
        os_file_close(handle);
        return 14;
    }
    if (strcmp(info->header.id + 8, "110") < 0) {
        os_file_close(handle);
        return 15;
    }
    if ((unsigned short)os_file_read(handle, &info->instrument, sizeof(info->instrument))
            != sizeof(info->instrument)) {
        os_file_close(handle);
        return 14;
    }
    os_file_close(handle);
    return 0;
}

int gf1_update_waveform(struct wave_struct *);
int gf1_wait_dma(void);
int gf1_dram_xfer(struct gf1_dma_buff *, unsigned long, unsigned long,
                  unsigned char, unsigned short);

#pragma pack(1)
struct layer_header {
    unsigned char duplicate, number;
    unsigned long size;
    unsigned char samples, reserved[40];
};
struct sample_header {
    char name[7];
    unsigned char fractions;
    unsigned long size, loop_start, loop_end;
    unsigned short sample_rate;
    unsigned long low_note, high_note, root_note;
    short tune;
    unsigned char balance, envelope_rate[6], envelope_offset[6];
    unsigned char tremolo_sweep, tremolo_rate, tremolo_depth;
    unsigned char vibrato_sweep, vibrato_rate, vibrato_depth;
    unsigned char modes;
    unsigned short scale_frequency, scale_factor;
    unsigned char reserved[36];
};
#pragma pack()

/* Preserve the low DOS error word, the BL envelope byte and the
 * patch pointer passed in EAX on allocation failure. */
unsigned short low_error(unsigned short);
#pragma aux low_error = parm nomemory [ax] value [ax] modify exact [];

unsigned char in_bl(unsigned char);
#pragma aux in_bl = parm nomemory [bl] value [bl] modify exact [];

struct patch *patch_arg(struct patch *);
#pragma aux patch_arg = parm nomemory [eax] value [eax] modify exact [];
int os_file_seek(int, long, int);

int gf1_load_patch(char *path, struct patchinfo *info, struct patch *patch,
                   struct gf1_dma_buff *buffer, unsigned short buffer_size,
                   unsigned char *storage, int flags)
{
    struct layer_header layer;
    struct sample_header sample;
    struct wave_struct *wave;
    unsigned short i;
    unsigned layers;
    unsigned index;
    unsigned k;
    unsigned m;
    int handle;
    int status;
    unsigned long remaining;
    unsigned long address;

    wave = (struct wave_struct *)storage;
    for (i = 0; i < info->header.wave_forms; i++)
        (wave++)->address = 0;
    for (k = 0; k < info->instrument.layers; k++)
        patch->layer[k] = 0;
    patch->nlayers = 0;
    layers = info->instrument.layers;
    patch->detune = 1024;
    if (file_error(handle = os_file_open(path)) < 0) {
        gf1_status = low_error(-handle);
        return 16;
    }
    if (handle == -1)
        return 17;
    status = (unsigned short)os_file_seek(handle, sizeof(*info), 0);
    if (status) {
        os_file_close(handle);
        return status;
    }
    /* The duplicate case uses the accumulated sample index. A fresh
       layer starts its waveform cursor at the beginning of storage. */
    index = 0;
    for (k = 0; k < layers; k++, index++) {
        status = os_file_read(handle, &layer, sizeof(layer)) & 65535U;
        if (status != sizeof(layer)) {
            os_file_close(handle);
            gf1_unload_patch(patch);
            return 14;
        }
        if (layer.duplicate) {
            patch->layer[k] = &((struct wave_struct *)storage)[index - 1];
            patch->waves[k] = patch->waves[k - 1];
        } else {
            patch->waves[k] = layer.samples;
            wave = (struct wave_struct *)storage;
            for (i = 0; (unsigned short)layer.samples > i; i++, index++, wave++) {
                status = (unsigned short)os_file_read(handle, &sample, sizeof(sample));
                if (status != sizeof(sample)) {
                    os_file_close(handle);
                    gf1_unload_patch(patch);
                    return 14;
                }
                if (i == 0)
                    patch->layer[k] = wave;
                wave->loop_start = sample.loop_start;
                wave->loop_end = sample.loop_end;
                wave->fractions = sample.fractions;
                wave->low_note = sample.low_note;
                wave->high_note = sample.high_note;
                wave->root_note = sample.root_note;
                wave->balance = sample.balance;
                wave->scale_frequency = sample.scale_frequency;
                wave->scale_factor = sample.scale_factor;
                wave->tremolo_sweep = sample.tremolo_sweep;
                wave->tremolo_rate = sample.tremolo_rate;
                wave->tremolo_depth = sample.tremolo_depth;
                wave->vibrato_sweep = sample.vibrato_sweep;
                wave->vibrato_rate = sample.vibrato_rate;
                wave->vibrato_depth = sample.vibrato_depth;
                wave->modes = sample.modes;
                wave->sample_rate = sample.sample_rate;
                wave->size = sample.size;
                for (m = 0; m < 6; m++) {
                    wave->envelope_rate[m] = in_bl(sample.envelope_rate[m]);
                    wave->envelope_offset[m] = sample.envelope_offset[m];
                }
                remaining = wave->size;
                if ((flags & PATCH_LOAD_8_BIT) && (wave->modes & 1))
                    address = gf1_malloc(remaining >> 1);
                else
                    address = gf1_malloc(remaining);
                if (!address) {
                    os_file_close(handle);
                    gf1_unload_patch(patch_arg(patch));
                    return 6;
                }
                wave->address = address;
                while (remaining) {
                    unsigned short chunk;
                    unsigned char control;
                    unsigned j;
                    chunk = buffer_size > remaining ? remaining : buffer_size;
                    remaining -= chunk;
                    if ((unsigned short)os_file_read(handle, buffer->vptr, chunk)
                            != (unsigned)chunk) {
                        os_file_close(handle);
                        gf1_unload_patch(patch);
                        return 14;
                    }
                    if ((flags & PATCH_LOAD_8_BIT) && (wave->modes & 1)) {
                        /* Keep the high byte of each 16-bit sample. */
                        for (m = 1, j = 0; m < chunk; m += 2, j++)
                            ((unsigned char *)buffer->vptr)[j] =
                                ((unsigned char *)buffer->vptr)[m];
                        chunk >>= 1;
                    }
                    status = gf1_wait_dma();
                    if (status)
                        goto failed;
                    control = 0;
                    if (!(flags & PATCH_LOAD_8_BIT) && (wave->modes & 1))
                        control = 0x40;
                    if (wave->modes & 2)
                        control |= 0x80;
                    status = gf1_dram_xfer(buffer, chunk, address, control, 1);
                    if (status) {
failed:
                        os_file_close(handle);
                        gf1_unload_patch(patch);
                        return status;
                    }
                    status = gf1_wait_dma();
                    if (status)
                        goto failed;
                    address += chunk;
                }
                if ((flags & PATCH_LOAD_8_BIT) && (wave->modes & 1)) {
                    wave->loop_start >>= 1;
                    wave->loop_end >>= 1;
                    wave->size >>= 1;
                    wave->modes &= ~1;
                }
                gf1_update_waveform(wave);
            }
        }
    }
    os_file_close(handle);
    patch->nlayers = layers;
    return 0;
}

void gf1_unload_patch(struct patch *patch)
{
    int i, j;
    struct wave_struct *wave;

    save_flags();
    gf1_enter1();
    gf1_midi_silence_patch_notes(patch);
    for (i = 0; i < patch->nlayers; i++) {
        wave = patch->layer[i];
        for (j = 0; j < patch->waves[i]; j++, wave++) {
            if (wave->address) {
                gf1_free(wave->address);
                wave->address = 0;
            }
        }
    }
    patch->nlayers = 0;
    gf1_midi_patch_removed(patch);
    gf1_leave();
    restore_flags();
}

void gf1_detune_patch(struct patch *patch, unsigned short detune)
{
    patch->detune = detune;
}
