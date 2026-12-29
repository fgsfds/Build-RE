#ifndef LOT7P_GFSCAN_H
#define LOT7P_GFSCAN_H

/* Empty register identities keep the voice pointer in ESI and the
   voice number in ECX across GF1 port and per-voice updates. */
struct note_voice *current_voice(struct note_voice *);
#pragma aux current_voice = parm nomemory [esi] value [esi] modify exact nomemory []
unsigned voice_index(unsigned);
#pragma aux voice_index = parm nomemory [ecx] value [ecx] modify exact nomemory []

#endif
