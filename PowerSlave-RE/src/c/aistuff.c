int TimeSlot[16];
#ifdef RELEASE_SEPT
extern int localclock;
#endif

void InitTimeSlot(void) {
    short i;
    for (i = 0; (int)i < 16; i++) {
        TimeSlot[i] = 0;
    }
}

#ifdef RELEASE_SEPT
/* Callers pass a positive period. Pick the least occupied phase,
 * then reserve its ticks in the rotating 16-tick window. */
short GrabTimeSlot(short nSlot) {
    short best = -1;
    short bestCount;
    short i;
    short tick;

    for (i = 0; i < nSlot; i++) {
        if (best < 0 || bestCount > TimeSlot[(i + localclock) & 15]) {
            bestCount = TimeSlot[(i + localclock) & 15];
            best = i;
        }
    }
    for (tick = best; (int)tick < 16; tick += nSlot) {
        TimeSlot[(tick + localclock) & 15]++;
    }
    return best;
}
#else
/* Retail retains the entry point but disables time-slot allocation. */
short GrabTimeSlot(short nSlot) {
    return -1;
}
#endif
