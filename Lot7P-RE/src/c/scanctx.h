#ifndef LOT7P_SCANCTX_H
#define LOT7P_SCANCTX_H

/* Watcom preserves ES across both callbacks. The conversion loops keep a
   live far destination in ES and ECX or ESI while they acquire input. */
struct lot7p_scan_state;
typedef int lot7p_read_fn(struct lot7p_scan_state *);
typedef void lot7p_unread_fn(int, struct lot7p_scan_state *);
#pragma aux lot7p_read_fn parm [eax] value [eax] modify exact [eax]
#pragma aux lot7p_unread_fn parm [eax] [edx] modify exact [eax edx]

struct lot7p_scan_state {
    lot7p_read_fn *read_byte;
    lot7p_unread_fn *unread_byte;
    const unsigned char *cursor;
    unsigned long conversion_limit;
    unsigned char flags;
    unsigned char padding[3];
};
typedef char lot7p_scan_state_widths[(sizeof(void *) == 4 &&
    sizeof(lot7p_read_fn *) == 4 &&
    sizeof(lot7p_unread_fn *) == 4 &&
    sizeof(unsigned long) == 4 && sizeof(struct lot7p_scan_state) == 20) ? 1 : -1];

#endif
