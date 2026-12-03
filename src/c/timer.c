extern int __cdecl AIL_register_timer(void *cb);
extern void __cdecl AIL_set_timer_frequency(int htimer, unsigned long freq);
extern void __cdecl AIL_start_timer(int htimer);
extern void __cdecl AIL_stop_timer(int htimer);
extern void __cdecl AIL_release_timer_handle(int htimer);
extern void timerhandler(void);
extern void bail2dos(const char *msg);
extern int htimer;

void inittimer(void) {
    htimer = AIL_register_timer((void *)timerhandler);
    if (htimer == -1) {
        bail2dos("Error registering timer!");
    }
    AIL_set_timer_frequency(htimer, 120);
    AIL_start_timer(htimer);
}

void uninittimer(void) {
    AIL_stop_timer(htimer);
    AIL_release_timer_handle(htimer);
    htimer = 0;
}
