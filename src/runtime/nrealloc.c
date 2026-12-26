extern void *_nmalloc(unsigned);
extern void _nfree(void *);
extern unsigned _nmsize(void *);
extern void *_nexpand(void *, unsigned);
extern unsigned char _Extender;
extern unsigned *__ReAllocDPMIBlock(unsigned *, unsigned);
extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy);

void *_nrealloc(void *block, unsigned size)
{
    void *new_block;
    unsigned previous;
    unsigned *tag;

    if (!block)
        return _nmalloc(size);
    if (!size) {
        _nfree(block);
        return 0;
    }

    previous = _nmsize(block);
    new_block = _nexpand(block, size);
    if (!new_block) {
        /* The DPMI service expects the size word and includes it in the request. */
        if ((unsigned)_Extender == 1) {
            tag = (unsigned *)block - 1;
            tag = __ReAllocDPMIBlock(tag, size + sizeof(unsigned));
            if (tag)
                return tag + 1;
        }

        new_block = _nmalloc(size);
        if (new_block) {
            memcpy(new_block, block, previous);
            _nfree(block);
        } else {
            /* Undo any partial expansion when a replacement cannot be obtained. */
            _nexpand(block, previous);
        }
    }
    return new_block;
}
