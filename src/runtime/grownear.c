/* Deer's CLIB3R near heap growth and DPMI backing store. */
#include "rtregion.h"
#include "rtbreak.h"

/* Empty pragmas pin the live values across unlink, allocation and growth.
 * They emit no instructions. */
extern HeapRegion *next_in_ecx(HeapRegion *);
#pragma aux next_in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [];
extern void *heap_in_ebx(void *);
#pragma aux heap_in_ebx = parm nomemory [ebx] value [ebx] modify exact nomemory [];
extern int hold_selector(int);
#pragma aux hold_selector = parm nomemory [ebx] value [ebx] modify exact nomemory [];
extern unsigned length_in_eax(unsigned);
#pragma aux length_in_eax = parm nomemory [eax] value [eax] modify exact nomemory [];
extern HeapRegion *heap_in_edx(HeapRegion *);
#pragma aux heap_in_edx = parm nomemory [edx] value [edx] modify exact nomemory [];
extern unsigned amount_in_edx(unsigned);
#pragma aux amount_in_edx = parm nomemory [edx] value [edx] modify exact nomemory [];
extern void hold_old_break(unsigned);
#pragma aux hold_old_break = parm nomemory [ebx] modify exact nomemory [];

extern unsigned char _X32VM;
extern unsigned __minreal, _amblksiz;
extern int __heap_enabled;
extern void _nfree(void *);

#define SYNC_BREAK() \
    do { \
        if (READ_DS_LIMIT && !_X32VM) \
            _curbrk = data_limit() + 1; \
    } while (0)

/* Each DPMI block carries an eight-byte header before the region.
 * A nonzero selector identifies DOS memory allocated as a fallback. */
typedef struct {
    unsigned handle;
    unsigned selector;
} Backing;

extern void free_dpmi(unsigned, unsigned short);
#pragma aux free_dpmi = "mov ah,5" "mov al,2" "int 31h" parm [esi] [di] modify exact [eax];
extern int free_dos(int);
#pragma aux free_dos = "push es" "mov es,ax" "mov ah,49h" "int 21h" "rcl eax,1" "ror eax,1" \
    "pop es" parm [eax] value [eax] modify exact [eax];
extern Backing *resize_dpmi(Backing *, unsigned, unsigned);
#pragma aux resize_dpmi = "mov di,[eax]" "mov si,[eax+2]" "mov ah,5" "mov al,3" "int 31h" \
    "sbb eax,eax" "inc eax" "je short done" "mov ax,bx" "shl eax,16" "mov ax,cx" \
    "mov [eax],di" "mov [eax+2],si" "done:" parm [eax] [ebx] [ecx] value [eax] modify exact \
    [eax ebx ecx esi edi];
extern int alloc_paras(unsigned);
#pragma aux alloc_paras = "mov ah,48h" "int 21h" "rcl eax,1" "ror eax,1" parm [ebx] value \
    [eax] modify exact [eax];
extern Backing *selector_base(int);
#pragma aux selector_base = "mov ah,0" "mov al,6" "int 31h" "mov eax,ecx" "shl eax,16" \
    "mov ax,dx" parm [ebx] value [eax] modify exact [eax ecx edx];

static unsigned *__LinkUpNewMHeap(HeapRegion *heap);
static int __AdjustAmount(unsigned *amount);

static void __unlink(HeapRegion *heap)
{
    HeapRegion *before, *after;

    if (heap == __MiniHeapRover)
        __MiniHeapRover = heap->next;
    if (heap == __nheapbeg)
        __nheapbeg = heap->next;
    before = heap->previous;
    after = heap->next;
    if (before)
        before->next = after;
    if (after)
        after->previous = before;
}

void __FreeDPMIBlocks(void)
{
    HeapRegion *heap = __nheapbeg;

    while (heap) {
        if (heap->free_list.previous->size + sizeof(*heap) == heap->size) {
            Backing *b = heap_in_ebx((Backing *)heap - 1);
            HeapRegion *next = heap->next;

            __unlink(heap_in_edx(heap));
            heap = next_in_ecx(next);
            if (!b->selector)
                free_dpmi(b->handle >> 16, b->handle);
            else
                free_dos(b->selector);
        } else {
            heap = heap->next;
        }
    }
}

unsigned *__ReAllocDPMIBlock(unsigned *block, unsigned requested)
{
    HeapRegion *heap;
    Backing *b;
    unsigned size, *tag, *rest, left;

    __FreeDPMIBlocks();
    for (heap = __nheapbeg; heap; heap = heap->next) {
        if ((unsigned)heap > (unsigned)block)
            break;
        if ((unsigned *)(heap + 1) == block && heap->allocated_blocks == 1) {
            __unlink(heap);
            b = (Backing *)heap - 1;
            if (b->selector)
                break;
            size = heap->size + sizeof(*b) + sizeof(unsigned) + (requested - (*block - 4));
            size = (size + 4095) & ~4095U;
            b = resize_dpmi(b, size >> 16, size);
            if (!b)
                return 0;
            heap = heap_in_ebx(b + 1);
            b->selector = 0;
            heap->size = size - sizeof(*b) - sizeof(unsigned);
            tag = __LinkUpNewMHeap(heap);
            heap->allocated_blocks = 1;
            requested = (requested + 1) & ~1U;
            left = *tag - requested;
            if (left >= sizeof(struct HeapNode)) {
                *tag = requested | 1;
                rest = (unsigned *)((char *)tag + requested);
                *rest = left | 1;
                ++heap->allocated_blocks;
                heap->largest_free = ~0U;
                _nfree(rest + 1);
            } else
                *tag |= 1;
            return tag;
        }
    }
    return 0;
}

/* Insert by address. Return the first tag with an empty free list. */
static unsigned *__LinkUpNewMHeap(HeapRegion *heap)
{
    HeapRegion *before = 0, *after;
    unsigned *tag;
    unsigned length;

    for (after = __nheapbeg; after; after = after->next) {
        if ((unsigned)heap < (unsigned)after)
            break;
        before = after;
    }
    heap->previous = before;
    heap->next = after;
    if (before)
        before->next = heap;
    else
        __nheapbeg = heap;
    if (after)
        after->previous = heap;

    length = length_in_eax(heap->size);
    heap->free_list.size = 0;
    heap->largest_before_rover = 0;
    heap->allocated_blocks = 0;
    heap->free_blocks = 0;
    heap->free_list.previous = &heap->free_list;
    heap->free_list.next = &heap->free_list;
    heap->rover = &heap->free_list;
    tag = (unsigned *)++heap;
    *tag = length - sizeof(*heap);
    *(unsigned *)((char *)tag + *tag) = ~0U;
    return tag;
}

unsigned __LastFree(void)
{
    struct HeapNode *node;
    unsigned end;

    if (__nheapbeg) {
        node = __nheapbeg->free_list.previous;
        end = (unsigned)node + node->size + 4;
        SYNC_BREAK();
        if (end == _curbrk)
            return node->size;
    }
    return 0;
}

static HeapRegion *RationalAlloc(volatile unsigned amount)
{
    Backing *b;
    HeapRegion *heap;
    int reserve, selector;
    unsigned bytes;
    int saved;
    unsigned high = amount, low = amount;

    high >>= 16;

    __FreeDPMIBlocks();
    b = (Backing *)allocate_dpmi(high, low);
    if (b) {
        bytes = amount;
        heap = (HeapRegion *)(b + 1);
        heap->size = bytes - sizeof(*b);
        b->selector = 0;
        return heap;
    }

    /* Reserve the caller's minimum conventional memory while looking
     * for a DOS block. Release that reservation on either outcome. */
    if (__minreal & 0xfff00000U)
        __minreal = 0xfffffU;
    if (amount <= 0x10000) {
        reserve = alloc_paras((__minreal >> 4) | 1);
        if (reserve >= 0) {
            selector = alloc_paras(amount >> 4);
            saved = hold_selector(selector);
            free_dos(reserve);
            if (selector >= 0) {
                b = selector_base(saved);
                heap = (HeapRegion *)++b;
                bytes = amount;
                b[-1].selector = selector;
                heap->size = amount_in_edx(bytes) - sizeof(*b);
                return heap;
            }
        }
    }
    return 0;
}

static int __CreateNewNHeap(unsigned amount)
{
    HeapRegion *heap;
    unsigned *tag;

    if (!__heap_enabled)
        return 0;
    if (_curbrk == ~1U)
        return 0;
    if (!__AdjustAmount(&amount))
        return 0;

    if ((int)_Extender == 1) {
        heap = RationalAlloc(length_in_eax(amount));
        if (heap)
            amount = heap->size;
    } else {
        heap = (HeapRegion *)allocate_dos(0x80004800U, amount);
        amount -= 4;
    }
    if (!heap)
        return 0;
    if (amount - 4 > amount)
        return 0;
    amount -= 4;
    if (amount < sizeof(HeapRegion) + sizeof(struct HeapNode))
        return 0;
    heap->size = amount;
    tag = __LinkUpNewMHeap(heap);
    amount = *tag;
    *tag = amount | 1;
    ++heap->allocated_blocks;
    heap->largest_free = ~0U;
    _nfree(tag + 1);
    return 1;
}

int __ExpandDGROUP(unsigned amount)
{
    unsigned end, old, *tag, result;
    HeapRegion *heap;

    if (SEPARATE_HEAP)
        return __CreateNewNHeap(amount);
    if (!__heap_enabled)
        return 0;
    if (_curbrk == ~1U)
        return 0;
    if (!__AdjustAmount(&amount))
        return 0;

    SYNC_BREAK();
    end = amount + _curbrk;
    if (end < _curbrk)
        end = ~1U;
    result = __brk(end);
    if (result == ~0U)
        return 0;
    old = result;
    if (old > ~7U)
        return 0;
    if (end <= old)
        return 0;
    amount = end - old;
    if (amount - 4 > amount)
        return 0;
    amount -= 4;

    for (heap = __nheapbeg; heap; heap = heap->next)
        if (!heap->next || ((unsigned)heap <= old && old < (unsigned)heap->next))
            break;

    /* An adjacent extension replaces the old end marker with a free
     * block. Otherwise the range gets its own region header. */
    if (heap && old - 4 == (unsigned)heap + heap->size) {
        amount += 4;
        heap->size += amount;
        hold_old_break(old);
        tag = (unsigned *)(old - 4);
        *(unsigned *)((char *)tag + amount) = ~0U;
    } else {
        if (amount < sizeof(HeapRegion) + sizeof(struct HeapNode))
            return 0;
        heap = (HeapRegion *)old;
        heap->size = amount;
        tag = __LinkUpNewMHeap(heap);
        amount = *tag;
    }
    *tag = amount | 1;
    ++heap->allocated_blocks;
    heap->largest_free = ~0U;
    _nfree(tag + 1);
    return 1;
}

static int __AdjustAmount(unsigned *amount)
{
    unsigned size = (*amount + 3) & ~3U;

    if (!size)
        return 0;
    if (SEPARATE_HEAP)
        size += sizeof(Backing);
    else
        size -= __LastFree();
    *amount = size;

    /* Include the region, a free-list node and the end marker. */
    size += sizeof(HeapRegion) + sizeof(struct HeapNode) + sizeof(unsigned);
    if (size < *amount)
        return 0;
    if (size < _amblksiz)
        size = _amblksiz & ~1U;
    *amount = size;
    size += 4095;
    if (size < *amount)
        return 0;
    *amount = size & ~4095U;
    return *amount != 0;
}
