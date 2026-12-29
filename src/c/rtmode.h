/* Adapted from Deer-RE 1a00edd. See docs/C-RESTORATION-PROGRESS.md. */
#ifndef RUNTIME_MODE_H
#define RUNTIME_MODE_H

/* Mode flags are tested in the low byte. Device state uses the next byte. */
typedef union {
    unsigned word;
    unsigned char bytes[4];
} DescriptorMode;

enum {
    MODE_READ = 1,
    MODE_WRITE = 2,
    MODE_BINARY = 0x40,
    MODE_APPEND = 0x80,
    DEVICE = 0x20,
    CHECKED = 0x40
};

unsigned __IOMode(int);
void __SetIOMode(int, unsigned);

#endif
