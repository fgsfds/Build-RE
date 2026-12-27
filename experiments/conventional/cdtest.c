/* No drive or game data required. Only use paths that return before
 * submitting an MSCDEX request, touching the BIOS or playing audio. */
#include <stdio.h>
#include <string.h>

#ifdef RELEASE_SEPT
#define playCDtrack playcdtrack
#define StopCD stopCD
#define INACTIVE_RESULT 1
#else
#define INACTIVE_RESULT 0
#endif

extern unsigned long Red2Sierra(unsigned long);
extern char *location_str(unsigned long);
extern int CDplaying(void);
extern int playCDtrack(short);
extern int fadecdaudio(void);
extern int setCDaudiovolume(short);
extern int StopCD(void);
extern int pauseCD(void);
extern int CheckCD(void);
extern int nCDLowestTrack, nCDHighestTrack;
extern short CDstatus, ErrorCount, curtrack, lasttrack;

short gMusicVolume, nCDTrackLength;
static int reports, waits;

void WaitTicks(int ticks) {
    waits++;
}

int MonoOut(const char *format, ...) {
    if (!strcmp(format, "tracktoplay (%d) > highest track (%d)\n")) reports |= 1;
    if (!strcmp(format, "tracktoplay (%d) < lowest track (%d)\n")) reports |= 2;
    return 0;
}

int main(void) {
    char *first;

    if (CDstatus || curtrack != -1 || lasttrack != -1) return 1;
    if (Red2Sierra(0x200) != 0 || Red2Sierra(0x1024a) != 4574) return 2;
    first = location_str(0);
    if (strcmp(first, "High sierra 0 ; 00:02.00")) return 3;
    if (location_str(4574) != first || strcmp(first, "High sierra 4574 ; 01:02.74")) return 4;

    CDstatus = 1;
    ErrorCount = 5;
    if (CheckCD() || ErrorCount != 0 || CDplaying() != INACTIVE_RESULT) return 5;
    if (StopCD() || pauseCD() || playCDtrack(1) || setCDaudiovolume(0)) return 6;
    if (fadecdaudio() != 1 || waits || reports) return 7;

    /* Out-of-range requests stop at the diagnostic before the drive query. */
    CDstatus = 4;
    nCDLowestTrack = 2;
    nCDHighestTrack = 5;
    if (playCDtrack(6) || reports != 1 || playCDtrack(1) || reports != 3) return 8;
    if (curtrack != -1 || lasttrack != -1 || nCDTrackLength || CDstatus != 4) return 9;
    puts("CD positions, offline state and track bounds passed");
    return 0;
}
