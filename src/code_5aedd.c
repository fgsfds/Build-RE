extern int __flush_(void *);
extern int flushall_(void);

int code_5aedd(void *stream)
{
    if (stream != 0)
        return __flush_(stream);
    (void)flushall_();
    return 0;
}
