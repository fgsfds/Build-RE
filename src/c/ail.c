typedef struct {
    int io;
    int irq;
    int dma_8_bit;
    int dma_16_bit;
    int max_rates[2];
} IO_PARMS;

typedef struct {
    unsigned char pad1[0x12];
    unsigned long env_name;
    IO_PARMS default_IO;
    unsigned char pad2[12];
    char env_val[128];
} VDI_HDR;

typedef struct {
    unsigned char pad[0x0c];
    VDI_HDR *VDI;
} AIL_DRIVER;

extern char *getenv(const char *name);
extern char *strncpy(char *dst, const char *src, unsigned int n);
extern int __cdecl AIL_disable_interrupts(void);
extern void __cdecl AIL_restore_interrupts(int flags);
extern int __cdecl AIL_call_driver(AIL_DRIVER *drvr, int fn, void *in, void *out);
extern void __cdecl AIL_uninstall_driver(AIL_DRIVER *drvr);
extern void __cdecl AIL_release_all_timers(void);
extern void __cdecl AILA_shutdown(void);

extern int entry;
extern int flags;
extern IO_PARMS AIL_last_IO_attempt;
extern int AIL_preference[];
extern AIL_DRIVER *AIL_driver[];

void __cdecl AIL_driver_server(AIL_DRIVER *drvr) {
    if (!entry) {
        entry = 1;
        flags = AIL_disable_interrupts();
        AIL_call_driver(drvr, 0x302, 0, 0);
        AIL_restore_interrupts(flags);
        entry = 0;
    }
}

int __cdecl AIL_API_set_preference(unsigned long number, int value) {
    int old;
    old = AIL_preference[number];
    AIL_preference[number] = value;
    return old;
}

IO_PARMS * __cdecl AIL_API_get_IO_environment(AIL_DRIVER *drvr) {
    char *env;
    unsigned long addr;

    addr = ((drvr->VDI->env_name >> 16) << 4) + (drvr->VDI->env_name & 0xffff);
    if (addr == 0) {
        return 0;
    }
    env = getenv((char *)addr);
    if (env == 0) {
        return 0;
    }
    strncpy(drvr->VDI->env_val, env, 0x80);
    if (AIL_call_driver(drvr, 0x303, 0, 0) == -1) {
        return 0;
    }
    AIL_last_IO_attempt = drvr->VDI->default_IO;
    return &AIL_last_IO_attempt;
}

void __cdecl AIL_API_shutdown(void) {
    int i;
    for (i = 15; i >= 0; i--) {
        if (AIL_driver[i] != 0) {
            AIL_uninstall_driver(AIL_driver[i]);
        }
    }
    AIL_release_all_timers();
    AILA_shutdown();
}
