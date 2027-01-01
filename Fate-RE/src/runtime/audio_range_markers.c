/* Empty entry points used to delimit the DOS audio memory-lock ranges.
 * In a conventional link, give each boundary its own return instruction.
 * Otherwise WCC can merge all identical empty routines in this unit. */

#ifdef HMI_BOUNDARY
/* Emit one ordinary _TEXT procedure at its position in the link. */
void HMI_BOUNDARY(void)
{
}
#else
#ifdef DISTINCT_MARKERS
#pragma code_seg("LOCK1")
#endif
void audio_empty_range_stub_64cfc(void)
{
}

#ifdef DISTINCT_MARKERS
#pragma code_seg("BACKEND")
#endif
void audio_backend_region_start(void)
{
}

#ifdef DISTINCT_MARKERS
#pragma code_seg("LOCK2")
#endif
void audio_empty_range_stub_66b74(void)
{
}

#ifdef DISTINCT_MARKERS
#pragma code_seg("LOCK3")
#endif
void audio_empty_range_stub_67005(void)
{
}

#ifdef DISTINCT_MARKERS
#pragma code_seg("INPUTBEGIN")
#endif
void audio_input_region_start(void)
{
}

#ifdef DISTINCT_MARKERS
#pragma code_seg("INPUTEND")
#endif
void audio_input_region_end(void)
{
}

#ifdef DISTINCT_MARKERS
#pragma code_seg("OUTPUTBEGIN")
#endif
void audio_output_region_start(void)
{
}

#ifdef DISTINCT_MARKERS
#pragma code_seg("OUTPUTEND")
#endif
void audio_output_region_end(void)
{
}
#endif
