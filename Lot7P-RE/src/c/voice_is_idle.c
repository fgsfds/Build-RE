extern volatile unsigned long lot7p_voice_busy;

/* Only the low byte of the comparison result is defined. The mask discards
   the rest of EAX, as in the character conversions in Fate and Deer. */
unsigned value_from_al(unsigned char);
#pragma aux value_from_al = parm [al] value [eax] modify exact []

int lot7p_voice_is_idle(void)
{
    return value_from_al(lot7p_voice_busy == 0) & 0xffu;
}

void lot7p_voice_idle_end(void) {}
