extern int TimeSlot[16];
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
short GrabTimeSlot(short nSlot) {
    short best = -1;
    short bestval;
    short i;
    for (i = 0; i < nSlot; i++) {
        if (best < 0 || bestval > TimeSlot[(i + localclock) & 15]) {
            best = i;
            bestval = TimeSlot[(i + localclock) & 15];
        }
    }
    for (i = best; (int)i < 16; i += nSlot) {
        TimeSlot[(i + localclock) & 15]++;
    }
    return best;
}
#else
int GrabTimeSlot(short nSlot) {
    return -1;
}
#endif
