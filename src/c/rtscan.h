/* Watcom DOS runtime adapted from Deer-RE a705c95. See docs/C-RESTORATION-PROGRESS.md. */
#ifndef RUNTIME_RTSCAN_H
#define RUNTIME_RTSCAN_H

/* The reader advances next. The scanner owns the remaining field
 * width. Only the end-of-input flag survives a new directive. */
typedef struct Input Input;
struct Input {
    int (*get)(Input *);
    void (*unget)(int, Input *);
    const char *next;
    int width;
    unsigned char flags;
    unsigned char padding[3];
};
enum { STORE = 1, AT_END = 2, FAR_PTR = 4, NEAR_PTR = 8, SHORT_ARG = 16,
       LONG_ARG = 32, EXTENDED = 64, POINTER = 128 };

#define INPUT_OFFSET(field) ((unsigned)&((Input *)0)->field)
typedef char input_size_check[sizeof(Input) == 20 ? 1 : -1];
typedef char input_cursor_at_8[INPUT_OFFSET(next) == 8 ? 1 : -1];
typedef char input_width_at_12[INPUT_OFFSET(width) == 12 ? 1 : -1];
typedef char input_flags_at_16[INPUT_OFFSET(flags) == 16 ? 1 : -1];
#undef INPUT_OFFSET

extern int __scnf(Input *, const char *, char **);

#endif
