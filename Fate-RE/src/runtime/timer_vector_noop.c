/* Empty timer-vector hook. */
#ifdef DISTINCT_MARKERS
#pragma code_seg("TIMERNOOP")
#endif
void timer_vector_noop(void)
{
}

#ifdef DISTINCT_MARKERS
#pragma code_seg("HELPEND")
#endif
void audio_helper_region_end(void)
{
}

#ifdef DISTINCT_MARKERS
#pragma code_seg("_TEXT")
#endif

/* The DOS timer interrupt vector used by the DPMI services. */
unsigned char timer_vector_number(void);
#pragma aux timer_vector_number value [bl] modify exact [ebx];
unsigned char timer_vector_number(void)
{
    return 8;
}
