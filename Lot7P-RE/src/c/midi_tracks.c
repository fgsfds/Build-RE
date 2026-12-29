/* SPDX-License-Identifier: GPL-2.0-or-later
 * Adapted from Apogee MIDI.C by James R. Dose, May 25, 1994.
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's linked 28-byte tracks and register ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

typedef struct midi_track {
    struct midi_track *next, *prev;
    unsigned long delay;
    int active, running_status;
    const unsigned char *start, *pos;
} midi_track;

typedef char midi_model[(sizeof(unsigned long) == 4 && sizeof(midi_track) == 28) ? 1 : -1];

extern midi_track *lot7p_midi_tracks;
extern unsigned lot7p_midi_active_tracks;

/* Fixed-width fields are big-endian, capped at four bytes. */
unsigned long lot7p_midi_read_number(const void *source, unsigned size)
{
    const unsigned char *bytes;
    unsigned long value;

    if (size > 4)
        size = 4;
    bytes = (const unsigned char *)source;
    value = 0;
    while (size--) {
        value <<= 8;
        value += *bytes++;
    }
    return value;
}

/* Each continuation bit promises another byte. Advance the track
   separately after each read, as in the original GET_NEXT_EVENT. */
unsigned long lot7p_midi_read_delta(midi_track *track)
{
    unsigned long value;
    unsigned char c;

    value = *track->pos;
    track->pos += 1;
    if (value & 0x80) {
        value &= 0x7f;
        do {
            c = *track->pos;
            track->pos += 1;
            value = (value << 7) + (c & 0x7f);
        } while (c & 0x80);
    }
    return value;
}

void lot7p_midi_reset_tracks(void)
{
    midi_track *track;

    lot7p_midi_active_tracks = 0;
    for (track = lot7p_midi_tracks; track; track = track->next) {
        lot7p_midi_active_tracks++;
        track->pos = track->start;
        track->delay = lot7p_midi_read_delta(track);
        track->active = 1;
        track->running_status = 0;
    }
}
