/* Watcom's fflush(NULL) flushes every stream and returns zero. */
int __flush(void *stream);
int flushall(void);

int mc_flush_stream(void *stream)
{
    if (stream)
        return __flush(stream);
    flushall();
    return 0;
}
