#ifndef BUILD_MESSAGE_H
#define BUILD_MESSAGE_H

/* The renderer copies the entire record, including the trailing NUL,
 * before checking the 32 dwords. Its source in CONST is byte aligned. */
struct EngineMessage {
    char text[128];
};

#endif
