#ifndef LOT7P_MOUSE_H
#define LOT7P_MOUSE_H

#include "dosregs.h"

/* INT 33h functions 53c1h and 5301h copy 10 and 14 bytes respectively.
   The first byte of the query response controls whether the driver stays active. */
struct extension_info { unsigned char type, reserved[9]; };
struct mouse_packet { unsigned char bytes[14]; };
typedef void (__far *mouse_handler)(int, int, int, int, int);
typedef void (*event_handler)(int, int, int, int, void __far *);

/* DPMI 0100h returns a selector and a segment. Each is read as the
   signed high word of a dword starting two bytes earlier. For the
   selector this overlaps the saved real-mode SS at the end of the image. */
#pragma pack(1)
union mouse_address {
    short word[2];
    long pair;
};
union mouse_scratch {
    struct {
        struct real_regs real;
        union mouse_address address;
    } buffers;
    struct {
        unsigned char prefix[sizeof(struct real_regs) - sizeof(short)];
        long selector_window;
    } release;
};
#pragma pack()
typedef char mouse_state_size[sizeof(union mouse_scratch) == 54 ? 1 : -1];
typedef char mouse_pointer_size[sizeof(void __far *) == 6 ? 1 : -1];

extern union mouse_scratch lot7p_mouse_scratch;
extern int lot7p_mouse_extension_byte, lot7p_mouse_ready;
extern void __far *lot7p_mouse_packet;
extern event_handler lot7p_mouse_callback;
extern struct lot7p_segments lot7p_mouse_segments;
extern union registers lot7p_mouse_interrupt;

extern void __far __loadds lot7p_mouse_callback_entry(int, int, int, int, int);
#pragma aux lot7p_mouse_callback_entry parm [eax] [ebx] [ecx] [edx] [esi]

extern int lot7p_dos_interrupt(int, union registers *, union registers *);
extern int lot7p_dos_interrupt_segments(int, union registers *, union registers *, struct lot7p_segments *);
extern void lot7p_save_segment_registers(struct lot7p_segments *);
extern void *lot7p_fill_bytes(void *, int, unsigned);
extern void __far *lot7p_get_interrupt_vector(unsigned long);
extern void __far *lot7p_allocate_mouse_packet(unsigned, short *, short *);
extern void lot7p_free_mouse_packet(int);
extern void lot7p_simulate_mouse_interrupt(struct real_regs *);
extern int lot7p_query_mouse_extension(struct extension_info __far *);
extern void lot7p_set_mouse_callback(event_handler, int);

#define MOUSE lot7p_mouse_scratch.buffers.real
#define ALLOCATION_SELECTOR lot7p_mouse_scratch.buffers.address.word[0]
#define ALLOCATION_SEGMENT lot7p_mouse_scratch.buffers.address.word[1]
#define RELEASE_SELECTOR (lot7p_mouse_scratch.release.selector_window >> 16)
#define REGS lot7p_mouse_interrupt
#define SEGS lot7p_mouse_segments
#define PACKET lot7p_mouse_packet

#endif
