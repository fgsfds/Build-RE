typedef struct _SAMPLE SAMPLE;
typedef void (__cdecl *EOS_CB)(SAMPLE *S);

struct _SAMPLE {
    unsigned char pad0[0x874];
    EOS_CB EOS;
    unsigned char pad1[0x14];
    int service_type;
};

extern void __cdecl VMM_lock_range(void *p1, void *p2);
extern void __cdecl VMM_unlock_range(void *p1, void *p2);
extern void __cdecl AIL_release_sample_handle(SAMPLE *S);
extern void __cdecl AIL_process_VOC_block(SAMPLE *S, int right_now);

extern int locked;

void AILSFILE_end(void);

void AILSFILE_start(void)
{
    if (!locked) {
        VMM_lock_range((void *)AILSFILE_start, (void *)AILSFILE_end);
        locked = 1;
    }
}

unsigned long __cdecl AIL_VOC_block_len(unsigned long *block)
{
    return *block >> 8;
}

void __cdecl AIL_VOC_terminate(SAMPLE *S)
{
    if (S->EOS) {
        S->EOS(S);
    }
    if (S->service_type > 0) {
        AIL_release_sample_handle(S);
    }
    S->service_type = -1;
}

void __cdecl AIL_VOC_EOS(SAMPLE *S)
{
    AIL_process_VOC_block(S, 1);
}

EOS_CB __cdecl AIL_API_register_EOF_callback(SAMPLE *S, EOS_CB cb)
{
    EOS_CB old;
    if (!S) {
        return 0;
    }
    old = S->EOS;
    S->EOS = cb;
    return old;
}

void AILSFILE_end(void)
{
    if (locked) {
        VMM_unlock_range((void *)AILSFILE_start, (void *)AILSFILE_end);
        locked = 0;
    }
}
