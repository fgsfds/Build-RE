void *_inline_memcpy(void *output, const void *source, unsigned size);
void *lot7p_copy_bytes(void *output, const void *source, unsigned size)
{
    return _inline_memcpy(output, source, size);
}
