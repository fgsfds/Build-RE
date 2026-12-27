/* Priority-32 startup callback. The loader provides a far pointer to
   the original DOS environment. Keep one near copy of all its strings. */
#pragma pack(1)
struct lot7p_environment_slot { unsigned char *text; };
#pragma pack()

extern struct lot7p_environment_slot *lot7p_environment_vector;
extern unsigned char *lot7p_environment_mask;
extern const unsigned char __far *lot7p_environment_source;
extern void *lot7p_allocate_memory(unsigned);
#pragma aux lot7p_allocate_memory modify exact [eax]
extern void lot7p_release_memory(void *);
#pragma aux lot7p_release_memory modify exact [eax]
extern void *_inline_memset(void *, int, unsigned);

#pragma aux lot7p_copy_environment modify exact [eax]
void lot7p_copy_environment(void)
{
    const unsigned char __far *p;
    const unsigned char __far *first;
    unsigned char *buf;
    struct lot7p_environment_slot *env;
    unsigned len;
    unsigned count;

    if (lot7p_environment_vector)
        return;
    count = 0;
    p = first = lot7p_environment_source;
    while (*p) {
        while (*p)
            ++p;
        ++count;
        ++p;
    }
    len = p - first;
    /* This allocator returns null for an empty environment. */
    buf = lot7p_allocate_memory(len);
    if (!buf)
        return;
    /* The ownership flags follow the null-terminated pointer array. */
    env = lot7p_allocate_memory((count + 1) * sizeof(*env) + count);
    if (env) {
        lot7p_environment_vector = env;
        count = 0;
        p = first;
        do {
            lot7p_environment_vector[count].text = buf;
            while ((*buf++ = *p++) != 0)
                ;
            ++count;
        } while (*p);
        lot7p_environment_vector[count].text = 0;
        lot7p_environment_mask = (unsigned char *)&lot7p_environment_vector[count + 1];
        _inline_memset(lot7p_environment_mask, 0, count);
    } else {
        lot7p_release_memory(buf);
    }
}
