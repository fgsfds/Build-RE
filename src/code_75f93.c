/* Watcom's _heapinfo carries a 16:32 far pointer even in the flat model. */
#pragma pack(push, 1)
typedef struct {
    void __far *block;
    unsigned size;
    int useflag;
} HeapEntry;
#pragma pack(pop)
typedef char heap_entry_size[sizeof(HeapEntry) == 14 ? 1 : -1];

enum { FREE_ENTRY = 1 };

extern volatile unsigned char state_b889;
extern int call_86b0a(HeapEntry *entry);

int code_75f93(unsigned address, unsigned mode)
{
    HeapEntry entry;

    if (state_b889 & 2)
        return -1;

    entry.block = 0;

    /* The heap walker reports the header four bytes before the allocation. */
    address -= 4;
    if (!mode)
        return 1;

    while (!call_86b0a(&entry)) {
        if (entry.block == (void *)address && entry.useflag != FREE_ENTRY)
            return 1;
    }
    return 0;
}
