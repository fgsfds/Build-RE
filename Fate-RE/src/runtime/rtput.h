#ifndef FATE_RTPUT_H
#define FATE_RTPUT_H

/* Adapted from Deer-RE 0b7e2a3. Watcom puts a private mem_putc in
   each of the sprintf and vsprintf members. */
typedef struct {
    char *next;
    unsigned state[3];
    int count;
} FormatSink;

typedef char format_sink_size[sizeof(FormatSink) == 20 ? 1 : -1];

static void mem_putc(FormatSink *out, char c)
{
    *out->next++ = c;
    ++out->count;
}

typedef void (*PutCharacter)(FormatSink *, char);
extern int __prtf(char *, const char *, void *, PutCharacter);
#pragma aux __prtf modify exact [eax edx ebx ecx];

#endif
