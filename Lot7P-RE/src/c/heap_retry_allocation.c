#include "heapreg.h"
#include "dosheap.h"

/* The span list and the free-block list are distinct. Each span has
   a twelve-byte header and an eight-byte end tag. */
struct heap_span {
    unsigned size;
    struct heap_span *prev, *next;
};

struct end_tag {
    unsigned size;
    unsigned *next;
};

extern unsigned long lot7p_heap_grow_size;
extern struct heap_span *lot7p_heap_block_head, *lot7p_heap_tail;
extern unsigned long lot7p_heap_tail_size(void);
#pragma aux lot7p_heap_tail_size modify exact [eax]
extern unsigned lot7p_allocate_dpmi_region(unsigned);
#pragma aux lot7p_allocate_dpmi_region modify exact [eax]
extern void lot7p_release_memory(void *);
#pragma aux lot7p_release_memory modify exact [eax]

/* Register-only identities at the allocator's two join points. */
extern unsigned usable(unsigned);
#pragma aux usable = parm [eax] value [eax] modify exact []
extern unsigned *block_start(unsigned *);
#pragma aux block_start = parm [edx] value [edx] modify exact []

extern unsigned dos_bytes(unsigned);
#pragma aux dos_bytes = parm [ebx] value [ebx] modify exact []

extern unsigned region_base(unsigned);
#pragma aux region_base = parm [esi] value [esi] modify exact []

int lot7p_grow_heap(unsigned amount)
{
    unsigned base, bytes, address, usable_bytes;
    struct heap_span *heap, *p, *prev;
    unsigned *start, *next;
    struct end_tag *end;

    if (lot7p_program_break == ~1U)
        return 0;
    amount = (amount + 3) & ~3U;
    if (!amount)
        return 0;
    if (SEPARATE_HEAP)
        amount += 8;
    else
        amount -= lot7p_heap_tail_size();
    bytes = amount + 32;
    if (bytes < amount)
        return 0;
    amount = bytes;
    if (amount < lot7p_heap_grow_size)
        amount = lot7p_heap_grow_size & ~1U;

    if (SEPARATE_HEAP) {
        amount = (amount + 4095) & ~4095U;
        if (lot7p_dos_extender_kind == 1)
            address = lot7p_allocate_dpmi_region(amount);
        else
            address = allocate_dos(dos_bytes(amount), 0x80004800U);
        if (!address)
            return 0;
        ((unsigned *)address)[0] = 0;
        ((unsigned *)address)[1] = 1;
        base = address + 8;
        amount -= 8;
    } else {
        amount += lot7p_program_break;
        if (amount < lot7p_program_break)
            amount = ~1U;
        address = lot7p_adjust_program_break(amount);
        if (address == ~0U)
            return 0;
        base = address;
        if (base > ~7U)
            return 0;
        if (amount <= base)
            return 0;
        amount -= base;
    }
    usable_bytes = usable(amount - 8);
    if (usable_bytes > amount)
        return 0;
    bytes = usable_bytes;

    /* Contiguous growth reuses the old eight-byte end tag. Otherwise
       insert the span in descending address order and relink its tags. */
    if (lot7p_heap_block_head) {
        p = lot7p_heap_block_head;
        if (base - 8 != region_base((unsigned)p) + p->size)
            goto insert;
        start = (unsigned *)(base - 8);
        bytes += 8;
        lot7p_heap_block_head->size += bytes;
        next = 0;
    } else {
insert:
        if (bytes < 24)
            return 0;
        heap = (struct heap_span *)base;
        heap->size = bytes;
        for (p = lot7p_heap_block_head; p; p = p->next) {
            if ((unsigned)p < (unsigned)heap)
                break;
        }
        if (!p) {
            heap->next = p;
            heap->prev = lot7p_heap_tail;
            if (lot7p_heap_tail) {
                lot7p_heap_tail->next = heap;
                next = (unsigned *)(lot7p_heap_tail + 1);
            } else {
                lot7p_heap_block_head = heap;
                next = 0;
            }
            lot7p_heap_tail = heap;
        } else {
            prev = p->prev;
            if (prev) {
                prev->next = heap;
                next = (unsigned *)(prev + 1);
            } else {
                lot7p_heap_block_head = heap;
                next = 0;
            }
            heap->prev = prev;
            p->prev = heap;
            heap->next = p;
            ((struct end_tag *)((unsigned)p + p->size))->next = (unsigned *)(heap + 1);
        }
        start = (unsigned *)(heap + 1);
        bytes -= sizeof(*heap);
        if ((unsigned)start <= (unsigned)lot7p_heap.rover && bytes > lot7p_heap.largest_before_rover)
            lot7p_heap.largest_before_rover = bytes;
    }
    /* Mark the new block allocated, then put it through normal release
       so the allocator coalesces any free neighbor. */
    start = block_start(start);
    end = (struct end_tag *)((unsigned)start + bytes);
    end->size = ~0U;
    end->next = next;
    *start = bytes | 1;
    lot7p_heap.largest = ~0U;
    ++lot7p_heap.allocated;
    lot7p_release_memory(start + 1);
    return 1;
}
