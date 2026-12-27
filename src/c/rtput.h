/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
#ifndef RUNTIME_PUT_H
#define RUNTIME_PUT_H

/* Each string formatter owns a private copy of this callback.
 * Only the destination and byte count are accessed here. */
typedef struct {
    char *next;
    unsigned state[3];
    int count;
} Output;

typedef char output_count_at_16[sizeof(Output) == 20 ? 1 : -1];

static void mem_putc(Output *out, char c)
{
    *out->next++ = (char)c;
    ++out->count;
}

extern int __prtf(char *, const char *, void *, void (*)(Output *, char));

#endif
