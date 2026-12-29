#include "gf1abi.h"
#include "gf1drv.h"
#include "gf1lock.h"

int gf1_update_waveform(struct wave_struct *wave);

void gf1_create_patch(struct patch *patch)
{
    int i;
    for (i = 0; i < 4; i++) {
        patch->layer[i] = 0;
        patch->waves[i] = 0;
    }
    patch->nlayers = 0;
    patch->detune = 1024;
}

int gf1_add_layer(struct patch *patch, int layer, struct wave_struct *waves)
{
    if (layer < 0 || layer >= 4)
        return 1;
    if (patch->layer[layer])
        return 2;
    patch->layer[layer] = waves;
    if (patch->nlayers < layer + 1)
        patch->nlayers = layer + 1;
    return 0;
}

/* The caller has installed the layer and allocated each 73-byte record.
 * Indices fit a nonnegative short with room for the count.
 * The getter also raises the wave count if needed. */
void gf1_get_waveform_info(struct patch *patch, int layer, int index, struct wave_struct *out)
{
    const unsigned char *src = (const unsigned char *)&patch->layer[layer][index];
    unsigned char *dest = (unsigned char *)out;
    unsigned i;

    for (i = 0; i < sizeof(*out); ++i)
        dest[i] = src[i];
    if (patch->waves[layer] < index + 1)
        patch->waves[layer] = index + 1;
}

void gf1_set_waveform_info(struct patch *patch, int layer, int index, const struct wave_struct *in)
{
    struct wave_struct *wave = &patch->layer[layer][index];
    const unsigned char *src = (const unsigned char *)in;
    unsigned char *dest = (unsigned char *)wave;
    unsigned i;

    save_flags();
    gf1_enter1();
    for (i = 0; i < sizeof(*in); ++i)
        dest[i] = src[i];
    gf1_update_waveform(wave);
    gf1_leave();
    restore_flags();
}
