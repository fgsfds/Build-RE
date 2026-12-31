/* Adapted from Deer-RE GF1MIDI. See LICENSES/README.md. */
extern int lot7p_pbs_msb[16];
extern unsigned long lot7p_gf1_log_table[12];
void lot7p_channel_pitch_bend(int, int);

/* Empty register contracts keep the channel offset in EAX and the
   lower index in EDI while the two divisions share EDX and EAX. */
int in_edi(int);
#pragma aux in_edi = parm nomemory [edi] value [edi] modify exact nomemory []
int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact nomemory []
int in_ecx(int);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory []
int in_ebx(int);
#pragma aux in_ebx = parm nomemory [ebx] value [ebx] modify exact nomemory []

/* Interpolate adjacent semitone ratios. Unity is 1024 in the GF1 driver.
 * For a downward bend use the reciprocal of the interpolated value. */
void lot7p_midi_pitch_bend(int channel, int lsb, int msb)
{
    int amount, fraction, ratio;
    unsigned note, next, index, next_index, octave, next_octave;
    unsigned long low, high;
    int range;
    unsigned char down = 0;

    range = in_ecx(*(int *)((unsigned char *)&lot7p_pbs_msb + in_eax(channel * 4)));
    if (range) {
        /* The two seven-bit data bytes give a signed offset from 8192.
           The controller caps this channel's range at 24 semitones. */
        amount = (lsb + (msb << 7) - 8192) * range;
        if (amount < 0) {
            down = 1;
            amount = -amount;
        }

        note = in_ebx(amount) >> 13;
        fraction = amount % 8192;
        index = (unsigned)in_edi(note % 12);
        next = in_ecx(note + 1);
        next_index = next % (unsigned)in_eax(12);
        octave = in_ebx(note / 12);
        next_octave = next / 12;

        low = lot7p_gf1_log_table[index] << octave;
        high = lot7p_gf1_log_table[next_index] << next_octave;
        low = in_ebx(low);
        ratio = (((high - low) * fraction) >> 13) + low;
        if (down)
            ratio = 1024 * 1024 / ratio;
    } else
        ratio = 1024;
    lot7p_channel_pitch_bend(channel, ratio);
}
