extern unsigned char _IsTable[];
#define isspace(c) (_IsTable[(unsigned char)((c) + 1)] & 2)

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
    unsigned char pad2[8];
    unsigned long prev_ISR;
    char env_val[128];
} VDI_HDR;

typedef struct {
    unsigned long seg;
    unsigned long sel;
    void *buf;
    VDI_HDR *VDI;
    int type;
    int initialized;
    int PM_ISR;
    int server;
    void (__cdecl *destructor)(void *);
    void *descriptor;
} AIL_DRIVER;

extern char *getenv(const char *name);
extern char *strncpy(char *dst, const char *src, unsigned int n);
extern unsigned int strlen(const char *s);
extern int _toupper(int c);
void AIL_start(void);
void AIL_end(void);
extern int __cdecl AIL_disable_interrupts(void);
extern void __cdecl AIL_restore_interrupts(int flags);
extern int __cdecl AIL_call_driver(AIL_DRIVER *drvr, int fn, void *in, void *out);
extern void __cdecl AIL_uninstall_driver(AIL_DRIVER *drvr);
extern void __cdecl AIL_set_preference(unsigned long number, int value);
extern void __cdecl AIL_release_timer_handle(int timer);
extern void __cdecl AIL_restore_USE16_ISR(int irq);
extern void __cdecl AIL_set_real_vect(unsigned long vectnum, unsigned long real_ptr);
extern void __cdecl MEM_free_DOS(void *buf, unsigned long seg, unsigned long sel);
extern void __cdecl MEM_free_lock(void *ptr, unsigned long size);
extern void __cdecl AIL_release_all_timers(void);
extern int __cdecl AILA_startup(void);
extern void __cdecl AILA_shutdown(void);
extern void __cdecl AILA_shutdown(void);
extern void __cdecl VMM_lock_range(void *p1, void *p2);
extern void __cdecl VMM_unlock_range(void *p1, void *p2);
extern void __cdecl VMM_lock(void *ptr, unsigned long size);
extern void __cdecl VMM_unlock(void *ptr, unsigned long size);

extern int entry;
extern int flags;
extern int locked;
extern IO_PARMS AIL_last_IO_attempt;
extern int AIL_preference[];
extern AIL_DRIVER *AIL_driver[];
extern char AIL_error[];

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
    *(IO_PARMS *)(&flags + 1) = drvr->VDI->default_IO;
    return (IO_PARMS *)(&flags + 1);
}

long __cdecl ASC_val(char *str, int base, char **end) {
    unsigned long i;
    int j;
    long total;
    int sign;

    total = 0;
    sign = 1;
    for (i = 0; i < strlen(str); i++) {
        if (str[i] == '-') {
            sign = -sign;
            continue;
        }
        if (isspace((unsigned char)str[i])) {
            continue;
        }
        for (j = 0; j < base; j++) {
            if (_toupper((unsigned char)str[i]) == "0123456789ABCDEF"[j]) {
                total = total * base + j;
                break;
            }
        }
        if (j == base) {
            break;
        }
    }
    if (end != 0) {
        *end = str + i;
    }
    return total * sign;
}

void __cdecl AIL_API_uninstall_driver(AIL_DRIVER *drvr) {
    int i;
    if (drvr->destructor != 0) {
        drvr->destructor(drvr->descriptor);
    }
    if (drvr->server != -1) {
        AIL_release_timer_handle(drvr->server);
    }
    if (drvr->initialized) {
        if (drvr->PM_ISR != -1) {
            AIL_restore_USE16_ISR(drvr->PM_ISR);
        }
        AIL_call_driver(drvr, 0x306, 0, 0);
    }
    AIL_set_real_vect(0x66, drvr->VDI->prev_ISR);
    MEM_free_DOS(drvr->buf, drvr->seg, drvr->sel);
    MEM_free_lock(drvr, sizeof(AIL_DRIVER));
    for (i = 0; i < 0x10; i++) {
        if (drvr == AIL_driver[i]) {
            AIL_driver[i] = 0;
        }
    }
}

int __cdecl AIL_API_startup(void) {
    int i;
    AIL_start();
    AIL_set_preference(0, 200);
    AIL_set_preference(1, 1);
    AIL_set_preference(2, 0x8000);
    AIL_set_preference(3, 100);
    AIL_set_preference(4, 16);
    AIL_set_preference(5, 100);
    AIL_set_preference(6, 655);
    AIL_set_preference(7, 0);
    AIL_set_preference(8, 0);
    AIL_set_preference(9, 1);
    AIL_set_preference(10, 120);
    AIL_set_preference(11, 8);
    AIL_set_preference(12, 127);
    AIL_set_preference(13, 1);
    AIL_set_preference(14, 0);
    AIL_set_preference(15, 2);
    AIL_set_preference(16, 1);
    AIL_set_preference(17, 1);
    for (i = 0; i < 0x10; i++) {
        AIL_driver[i] = 0;
    }
    AIL_error[0] = 0;
    return AILA_startup();
}

void __cdecl AIL_API_shutdown(void) {
    int i;
    for (i = 0xf; i >= 0; i--) {
        if (AIL_driver[i] != 0) {
            AIL_uninstall_driver(AIL_driver[i]);
        }
    }
    AIL_release_all_timers();
    AILA_shutdown();
}

void AIL_start(void) {
    if (!locked) {
        VMM_lock_range((void *)AIL_start, (void *)AIL_end);
        VMM_lock(AIL_driver, 0x40);
        VMM_lock(AIL_preference, 0x48);
        VMM_lock(AIL_error, 0x100);
        VMM_lock(&AIL_last_IO_attempt, 0x18);
        VMM_lock(&entry, 4);
        VMM_lock(&flags, 4);
        locked = 1;
    }
}

void AIL_end(void) {
    if (locked) {
        VMM_unlock_range((void *)AIL_start, (void *)AIL_end);
        VMM_unlock(AIL_driver, 0x40);
        VMM_unlock(AIL_preference, 0x48);
        VMM_unlock(AIL_error, 0x100);
        VMM_unlock(&AIL_last_IO_attempt, 0x18);
        VMM_unlock(&entry, 4);
        VMM_unlock(&flags, 4);
        locked = 0;
    }
}
