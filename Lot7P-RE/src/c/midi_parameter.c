/* Adapted from Deer-RE GF1MIDI. See LICENSES/README.md. */
extern int lot7p_pbs_msb[16];
extern unsigned lot7p_pbs_lsb[16];
extern int lot7p_rpn_msb[16];
extern int lot7p_rpn_lsb[16];
extern int lot7p_channel_volume[16];
extern int lot7p_channel_expression[16];

void lot7p_channel_pitch_bend(int, int);
void lot7p_set_vibrato(int, int);
void lot7p_change_channel_volume(int, int);
void lot7p_set_channel_balance(int, int);
void lot7p_channel_sustain(int, int);
void lot7p_silence_channel(int);

/* Empty register declarations preserve the two fine-controller exits
   and keep the reset constants live across the pitch and volume calls. */
int in_edx(int);
#pragma aux in_edx = parm nomemory [edx] value [edx] modify exact nomemory []
int in_edi(int);
#pragma aux in_edi = parm nomemory [edi] value [edi] modify exact nomemory []
int in_esi(int);
#pragma aux in_esi = parm nomemory [esi] value [esi] modify exact nomemory []

void lot7p_midi_parameter(int channel, int number, int value)
{
    switch (number) {
    case 1:
        lot7p_set_vibrato(channel, value);
        break;
    /* RPN 0 selects bend sensitivity. The original clamps the coarse
       range only. Fine increments and decrements wrap at 32 bits. */
    case 6:
        if (!lot7p_rpn_msb[channel] && !lot7p_rpn_lsb[channel]) {
            if (value > 24)
                value = 24;
            lot7p_pbs_msb[channel] = value;
        }
        break;
    case 38:
        if (!lot7p_rpn_msb[channel] && !lot7p_rpn_lsb[channel])
            lot7p_pbs_lsb[channel] = value;
        break;
    case 96:
        if (!lot7p_rpn_msb[channel] && !lot7p_rpn_lsb[channel])
            lot7p_pbs_lsb[channel] += value;
        break;
    case 97:
        if (!lot7p_rpn_msb[channel] && !lot7p_rpn_lsb[channel])
            lot7p_pbs_lsb[channel] -= value;
        break;
    case 7:
        lot7p_channel_volume[channel] = value;
        lot7p_change_channel_volume(channel,
            (int)((unsigned)value * lot7p_channel_expression[channel]) / 127);
        break;
    case 10:
        lot7p_set_channel_balance(value, channel);
        break;
    case 11:
        lot7p_channel_expression[channel] = value;
        lot7p_change_channel_volume(channel,
            (int)((unsigned)value * lot7p_channel_volume[channel]) / 127);
        break;
    case 64:
        lot7p_channel_sustain(channel, value >= 64);
        break;
    case 100:
        lot7p_rpn_lsb[channel] = value;
        break;
    case 101:
        lot7p_rpn_msb[channel] = value;
        break;
    case 121: {
        int volume, expression;
        lot7p_channel_sustain(channel, 0);
        lot7p_set_vibrato(channel, 0);
        lot7p_channel_pitch_bend(channel, 1024);
        volume = in_esi(100);
        expression = in_edi(127);
        lot7p_channel_volume[channel] = volume;
        lot7p_channel_expression[channel] = expression;
        lot7p_change_channel_volume(channel, volume);
        /* The original reset call reverses the usual balance arguments. */
        lot7p_set_channel_balance(channel, -1);
        break;
    }
    case 120:
    case 123:
    case 124:
    case 125:
    case 126:
    case 127:
        lot7p_silence_channel(channel);
        /* Fall through. Both fine controls leave the coarse levels intact. */
    case 39:
        in_edx(number);
        break;
    case 43:
        in_edx(number);
        break;
    }
}
