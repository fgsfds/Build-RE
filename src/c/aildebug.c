extern void __cdecl VMM_lock_range(void *p1, void *p2);
extern void __cdecl VMM_unlock_range(void *p1, void *p2);
extern void __cdecl VMM_lock(void *ptr, unsigned long size);
extern void __cdecl AIL_API_lock(void);
extern void __cdecl AIL_API_unlock(void);
extern int __cdecl AIL_API_disable_interrupts(void);
extern void __cdecl AIL_API_restore_interrupts(int flags);
extern int __cdecl AIL_API_background(void);

extern int locked;
extern int debug;
extern int sys_debug;
extern void *file;
extern int vhours;
extern int vmins;
extern int vsecs;
extern int vcentisecs;
extern int stamp;

void AILDEBUG_end(void);

void AILDEBUG_start(void) {
    if (!locked) {
        VMM_lock_range((void *)AILDEBUG_start, (void *)AILDEBUG_end);
        VMM_lock(&debug, 4);
        VMM_lock(&sys_debug, 4);
        VMM_lock(&file, 4);
        VMM_lock(&vhours, 4);
        VMM_lock(&vmins, 4);
        VMM_lock(&vsecs, 4);
        VMM_lock(&vcentisecs, 4);
        VMM_lock(&stamp, 4);
        locked = 1;
    }
}

void __cdecl TIME_callback(void) {
    if (vhours == 99 && vmins == 59 && vsecs == 59 && vcentisecs == 99) {
        return;
    }
    vcentisecs++;
    if (vcentisecs == 100) {
        vcentisecs = 0;
        vsecs++;
        if (vsecs == 60) {
            vsecs = 0;
            vmins++;
            if (vmins == 60) {
                vmins = 0;
                vhours++;
            }
        }
    }
}

void __cdecl AIL_lock(void) {
    AIL_API_lock();
}

void __cdecl AIL_unlock(void) {
    AIL_API_unlock();
}

int __cdecl AIL_disable_interrupts(void) {
    return AIL_API_disable_interrupts();
}

void __cdecl AIL_restore_interrupts(int flags) {
    AIL_API_restore_interrupts(flags);
}

int __cdecl AIL_background(void) {
    return AIL_API_background();
}

void AILDEBUG_end(void) {
    if (locked) {
        VMM_unlock_range((void *)AILDEBUG_start, (void *)AILDEBUG_end);
        locked = 0;
    }
}
