/* Watcom DOS runtime adapted from Deer-RE 0562f2d. See docs/C-RESTORATION-PROGRESS.md. */
#ifndef RUNTIME_RTPUT_H
#define RUNTIME_RTPUT_H

/* EU compares promoted bytes. The two PowerSlave builds use byte tests. */
#ifdef RELEASE_EU
#define FORMAT_BYTE(c) ((int)(c))
#else
#define FORMAT_BYTE(c) (c)
#endif

/* The parser sets length to the precision. Conversion then sets it to
 * the number of characters for the output loop. Both writers advance
 * count at offset 16. The prefix starts at offset 23. */
typedef struct {
    char *destination;
    int width, length, precision_zeros;
    int count;
    unsigned char flags, conversion, pad;
    char prefix[5];
} FormatState;

typedef char output_size_check[sizeof(FormatState) == 28 ? 1 : -1];
#define OUTPUT_OFFSET(field) ((unsigned)&((FormatState *)0)->field)
typedef char output_count_at_16[OUTPUT_OFFSET(count) == 16 ? 1 : -1];
typedef char output_prefix_at_23[OUTPUT_OFFSET(prefix) == 23 ? 1 : -1];
#undef OUTPUT_OFFSET

typedef void FormatWriter(FormatState *, int);
typedef FormatWriter *PutCharacter;

extern int __prtf(void *, const char *, char **, PutCharacter);

#ifdef RUNTIME_MEMORY_OUTPUT
/* sprintf and vsprintf each own a private copy. */
static void mem_putc(FormatState *out, int c)
{
    int byte = (char)c;
    *out->destination++ = byte;
    ++out->count;
}
#endif

#endif
