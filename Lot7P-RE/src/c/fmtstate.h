#ifndef LOT7P_FMTSTATE_H
#define LOT7P_FMTSTATE_H

/* Common state for stream and memory output. The longest prefix is 0x or 0X. */
struct lot7p_output_state {
    union {
        void *stream;
        unsigned char *cursor;
    } output;
    unsigned long width;
    unsigned long precision;
    unsigned long precision_zeros;
    unsigned long count;
    unsigned char flags, conversion, padding, prefix[3];
    unsigned char reserved_tail[2];
};
typedef char format_widths[
    (sizeof(unsigned long) == 4 && sizeof(int) == 4 && sizeof(short) == 2 &&
     sizeof(void *) == 4 && sizeof(void __far *) == 6 &&
     sizeof(struct lot7p_output_state) == 28 &&
     (long)0xffffffffUL == -1L && (short)0xffff == -1) ? 1 : -1];

/* The language runtime's floating output callback returns a far pointer
   into the conversion buffer supplied by the format engine. */
typedef char __far *(*lot7p_float_output)(char *, char **, struct lot7p_output_state *);
char __far *lot7p_format_floating_argument(char *, char **, struct lot7p_output_state *);

#endif
