/* The default out-of-memory hook declines a further attempt. */
int lot7p_need_memory(unsigned bytes)
{
    return 0;
}
