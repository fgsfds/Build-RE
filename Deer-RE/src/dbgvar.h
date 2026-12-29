/* The slot writer accepts indices 0..9. Slots 5..9 overlap the start of the
 * 32-byte formatting buffer used by the five debug readouts. */
#ifndef DEER_DEBUG_VARS_H
#define DEER_DEBUG_VARS_H

union debug_storage {
    unsigned slots[10];
    struct {
        int values[5];
        char buffer[32];
    } text;
};

extern union debug_storage debug;
typedef char debug_storage_size[sizeof(union debug_storage) == 52 ? 1 : -1];

#endif
