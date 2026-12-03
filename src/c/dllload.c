extern void *memcpy(void *dst, const void *src, unsigned int n);
extern long lseek(int fd, long offset, int origin);
extern int read(int fd, void *buf, unsigned int n);

extern int __cdecl VMM_lock_range(void *p1, void *p2);
extern int __cdecl VMM_unlock_range(void *p1, void *p2);
extern int __cdecl VMM_lock(void *ptr, unsigned long size);
extern int __cdecl VMM_unlock(void *ptr, unsigned long size);

typedef void *(*alloc_fn)(unsigned int size);
typedef void (*free_fn)(void *ptr);

extern alloc_fn MEM_alloc;
extern free_fn MEM_free;

long __cdecl DLL_read(int handle, long offset, int flags, void *buf, unsigned long count)
{
    long end;
    end = offset + count;
    if (flags & 1) {
        memcpy(buf, (char *)handle + offset, count);
    } else {
        lseek(handle, offset, 0);
        read(handle, buf, count);
    }
    return end;
}

alloc_fn __cdecl MEM_use_malloc(alloc_fn fn)
{
    alloc_fn old;
    old = MEM_alloc;
    MEM_alloc = fn;
    return old;
}

free_fn __cdecl MEM_use_free(free_fn fn)
{
    free_fn old;
    old = MEM_free;
    MEM_free = fn;
    return old;
}

void *__cdecl MEM_alloc_lock(unsigned long size)
{
    void *ptr;
    ptr = MEM_alloc(size);
    if (ptr) {
        VMM_lock(ptr, size);
    }
    return ptr;
}

void __cdecl MEM_free_lock(void *ptr, unsigned long size)
{
    if (ptr) {
        VMM_unlock(ptr, size);
        MEM_free(ptr);
    }
}

int __cdecl VMM_lock(void *ptr, unsigned long size)
{
    return VMM_lock_range(ptr, (char *)ptr + size);
}

int __cdecl VMM_unlock(void *ptr, unsigned long size)
{
    return VMM_unlock_range(ptr, (char *)ptr + size);
}
