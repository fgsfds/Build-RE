#include <dos.h>
#include <stdio.h>
#include <string.h>
#pragma intrinsic(_fmemset)

/* The IOCTL packet lives in DOS memory and has no padding. Its transfer
 * address is the real-mode address. The CPU accesses it through selectorb. */
#pragma pack(1)
typedef struct {
    unsigned char length, unit, command;
    unsigned short status;
    unsigned char reserved[8], media;
    unsigned long transfer;
    unsigned short count, start;
    unsigned long volumeID;
} CD_REQUEST;
#pragma pack()
typedef char CDRequestSize[sizeof(CD_REQUEST) == 0x1a ? 1 : -1];

typedef struct {
    CD_REQUEST __far *ptr;
    struct SREGS sregs;
    union REGS regs;
    struct {
        long edi;
        long esi;
        long ebp;
        long reserved;
        long ebx;
        long edx;
        long ecx;
        long eax;
        short flags;
        unsigned short es;
        unsigned short ds;
        unsigned short fs;
        unsigned short gs;
        unsigned short ip;
        unsigned short cs;
        unsigned short sp;
        unsigned short ss;
    } rmiregs;
} CD_CMD;

#ifdef RELEASE_SEPT
#define playCDtrack playcdtrack
#define StopCD stopCD
#endif

extern void exit(int status);
extern void setvmode(unsigned);
#ifdef RELEASE_EU
#pragma aux setvmode = "int 10h" parm [eax]
#endif

extern void WaitTicks(int ticks);
extern int MonoOut(const char *fmt, ...);
extern short gMusicVolume;
extern short nCDTrackLength;

int StepFadeCDaudio(void);
int CDplaying(void);
int CheckCD(void);
int playCDtrack(short track);
int setCDaudiovolume(short vol);

short CDstatus = 0;
short ErrorCount = 0;
short CDunit = 0;
unsigned long dossegment = 0;
unsigned long selector = 0;
unsigned long dossegmentb = 0;
unsigned long selectorb = 0;
short curtrack = -1;
short lasttrack = -1;
static short nLastVolumeSet = 0;

#pragma data_seg("_BSS", "BSS")
long lTrackStart[32] = { 0 };
unsigned long total_time = 0;
int nCDHighestTrack = 0;
int CDROM = 0;
int nCDLowestTrack = 0;
CD_CMD cmd = { 0 };
#pragma data_seg()

int CDRomdrivecheck(unsigned short drive) {
    union REGS regs;
    regs.w.ax = 0x150b;
    regs.w.bx = 0;
    regs.w.cx = drive;
    int386(0x2f, &regs, &regs);
    if ((int)regs.w.bx == 0xadad) {
        if (regs.w.ax) {
            return 1;
        }
        return 0;
    }
    return -1;
}

void CallDevice(void) {
    segread(&cmd.sregs);
    memset(&cmd.rmiregs, 0, sizeof(cmd.rmiregs));
    cmd.rmiregs.eax = 0x1510;
    cmd.rmiregs.ecx = CDunit;
    cmd.rmiregs.edx = 0;
    cmd.rmiregs.es = dossegment;
    cmd.regs.h.bl = 0x2f;
    cmd.regs.w.ax = 0x300;
    cmd.regs.h.bh = 0;
    cmd.regs.w.cx = 0;
    cmd.sregs.es = FP_SEG(&cmd.rmiregs);
    cmd.regs.x.edi = FP_OFF(&cmd.rmiregs);
    int386x(0x31, &cmd.regs, &cmd.regs, &cmd.sregs);
}

int check_mscdex(void) {
    union REGS regs;
    regs.w.ax = 0x1500;
    regs.w.bx = 0;
    int386(0x2f, &regs, &regs);
    if (regs.w.bx == 0) {
        return 0;
    }
    CDunit = regs.w.cx;
    return regs.w.cx;
}

#define PREPARE_READ(buffer, bytes) do { \
    _fmemset(cmd.ptr, 0, sizeof(*cmd.ptr)); \
    _fmemset((buffer), 0, (bytes)); \
    cmd.ptr->length = sizeof(*cmd.ptr); \
    cmd.ptr->unit = 0; \
    cmd.ptr->command = 3; \
    cmd.ptr->media = 0; \
    cmd.ptr->transfer = dossegmentb; \
    cmd.ptr->count = (bytes); \
    cmd.ptr->start = 0; \
    cmd.ptr->volumeID = 0; \
} while (0)

unsigned long GetCDDeviceStatus(void) {
    unsigned char __far *p = MK_FP(selectorb, 0);
    PREPARE_READ(p, 5);
    p[0] = 6;
    CallDevice();
    return *(unsigned long __far *)(p + 1);
}

int GetAudioStatus(void) {
    unsigned char __far *p = MK_FP(selectorb, 0);
    PREPARE_READ(p, 11);
    p[0] = 15;
    CallDevice();
    return *(unsigned short __far *)(p + 1);
}

int GetDiskInfo(void) {
    unsigned char __far *p = MK_FP(selectorb, 0);
    PREPARE_READ(p, 7);
    p[0] = 10;
    CallDevice();
    nCDLowestTrack = p[1];
    nCDHighestTrack = p[2];
    /* Leave the final slot for the lead-out. */
    if (nCDHighestTrack > 30) {
        nCDHighestTrack = 30;
    }
    total_time = *(unsigned long __far *)(p + 3);
    return cmd.ptr->status;
}

int GetTrackInfo(int track, unsigned long *loc, unsigned char *attr) {
    unsigned char __far *p = MK_FP(selectorb, 0);
    PREPARE_READ(p, 7);
    p[0] = 0xb;
    p[1] = (unsigned char)track;
    CallDevice();
    *loc = *(unsigned long __far *)(p + 2);
    *attr = p[6];
    return cmd.ptr->status;
}

int SeekTrack(unsigned long location) {
    unsigned char __far *p = MK_FP(selector, 0);
    _fmemset(p, 0, 0x18);
    p[0] = 0x18;
    p[2] = 0x83;
    p[0xd] = 1;
    *(unsigned short __far *)(p + 0x12) = 0;
    p[1] = 0;
    *(unsigned long __far *)(p + 0xe) = 0;
    *(unsigned long __far *)(p + 0x14) = location;
    CallDevice();
    return *(unsigned short __far *)(p + 3);
}

int PlayAudio(unsigned long start, unsigned long len) {
    unsigned char __far *p = MK_FP(selector, 0);
    _fmemset(p, 0, 0x16);
    p[0] = 0x16;
    p[2] = 0x84;
    p[0xd] = 1;
    p[1] = 0;
    *(unsigned long __far *)(p + 0xe) = start;
    *(unsigned long __far *)(p + 0x12) = len;
    CallDevice();
    return *(unsigned short __far *)(p + 3);
}

int ResumeAudio(void) {
    _fmemset(cmd.ptr, 0, sizeof(*cmd.ptr));
    cmd.ptr->length = 0x16;
    cmd.ptr->unit = 0;
    cmd.ptr->command = 0x88;
    CallDevice();
    return cmd.ptr->status;
}

int StopAudio(void) {
    _fmemset(cmd.ptr, 0, sizeof(*cmd.ptr));
    cmd.ptr->length = 0x0d;
    cmd.ptr->unit = 0;
    cmd.ptr->command = 0x85;
    CallDevice();
    if (curtrack >= 0) {
        lasttrack = curtrack;
    }
    curtrack = -1;
    return cmd.ptr->status;
}

unsigned long Red2Sierra(unsigned long red) {
    unsigned char m = (unsigned char)((red >> 16) & 0xff);
    unsigned char s = (unsigned char)((red >> 8) & 0xff);
    unsigned char f = (unsigned char)(red & 0xff);
    return (unsigned long)m * 4500 + (unsigned long)s * 75 + (unsigned long)f - 150;
}

/* The DOS routine constructs a local request but calls the device with
 * the shared packet. Its two output reads therefore see stack residue.
 * Keep this unused path out of the standalone tests. */
int GetVolSize(unsigned long *out) {
    unsigned char req[0x1c];
    unsigned char buf[8];
    req[0] = 0x1a;
    req[1] = 0;
    req[2] = 3;
    req[0xd] = 0;
    *(unsigned long *)(req + 0xe) = dossegmentb;
    *(unsigned short *)(req + 0x12) = 5;
    *(unsigned short *)(req + 0x14) = 0;
    *(unsigned long *)(req + 0x16) = 0;
    buf[0] = 8;
    CallDevice();
    *out = *(unsigned long *)(buf + 1);
    return *(unsigned short *)(req + 3);
}

int SetVolume(int vol) {
    unsigned char __far *p = MK_FP(selectorb, 0);
    _fmemset(cmd.ptr, 0, sizeof(*cmd.ptr));
    _fmemset(p, 0, 9);
    p[0] = 3;
    p[3] = 1;
    p[5] = 2;
    p[7] = 3;
    p[1] = 0;
    p[2] = (unsigned char)vol;
    p[4] = (unsigned char)vol;
    p[6] = (unsigned char)vol;
    p[8] = (unsigned char)vol;
    cmd.ptr->length = sizeof(*cmd.ptr);
    cmd.ptr->command = 0xc;
    cmd.ptr->unit = 0;
    cmd.ptr->transfer = dossegmentb;
    cmd.ptr->count = 9;
    CallDevice();
    return cmd.ptr->status;
}

int GetVolume(void) {
    unsigned char __far *p = MK_FP(selectorb, 0);
    _fmemset(cmd.ptr, 0, sizeof(*cmd.ptr));
    _fmemset(p, 0, 9);
    p[0] = 4;
    cmd.ptr->length = sizeof(*cmd.ptr);
    cmd.ptr->command = 3;
    cmd.ptr->unit = 0;
    cmd.ptr->transfer = dossegmentb;
    cmd.ptr->count = 9;
    CallDevice();
    return p[2];
}

int GetQChannelInfo(void) {
    unsigned char __far *p = MK_FP(selectorb, 0);
    PREPARE_READ(p, 11);
    p[0] = 12;
    CallDevice();
    return cmd.ptr->status;
}

char *location_str(unsigned long location) {
#pragma data_seg("_BSS", "BSS")
    static char locationText[256] = { 0 };
#pragma data_seg()
    long frames = location % 75;
    long seconds = (location + 150) / 75;
    long minutes = seconds / 60;
    seconds %= 60;
    sprintf(locationText, "High sierra %ld ; %02ld:%02ld.%02ld",
            (long)location, minutes, seconds, frames);
    return locationText;
}

int initcdaudio(void) {
    union REGS regs;
    if (!check_mscdex()) {
        CDstatus = 1;
#ifdef RELEASE_EU
        setvmode(3);
        printf("No MSCDEX driver installed!\n");
        exit(0);
#endif
        return 0;
    }
    regs.x.eax = 0x100;
    regs.x.ebx = 2;
    int386(0x31, &regs, &regs);
    if (regs.x.cflag) {
        return 0;
    }
    selector = regs.w.dx;
    dossegment = regs.x.eax;
    cmd.ptr = MK_FP(selector, 0);
    regs.x.eax = 0x100;
    regs.x.ebx = 1;
    int386(0x31, &regs, &regs);
    if (regs.x.cflag) {
        return -1;
    }
    selectorb = regs.w.dx;
    dossegmentb = regs.x.eax << 16;
    CDunit = 0;
    CheckCD();
    return nCDHighestTrack;
}

int DataTrackOnCD(void) {
    unsigned long loc;
    unsigned char attr;
    int i;
    int count = 0;
    for (i = 0; i < nCDHighestTrack + 1; i++) {
        GetTrackInfo(i, &loc, &attr);
        if ((int)(unsigned char)(attr & 0x40)) {
            count++;
        }
    }
    return count;
}

int CheckCD(void) {
    int i;
    signed char dataTracks = 0;
    unsigned char attr;
    unsigned long loc;
    ErrorCount = 0;
    if ((int)CDstatus == 1) {
        return 0;
    }
    if (!check_mscdex()) {
        CDstatus = 1;
        return 0;
    }
    if ((int)(unsigned short)(GetQChannelInfo() & 0x8000)) {
        CDstatus = 2;
    }
    if ((int)(unsigned short)(GetDiskInfo() & 0x8000)) {
        CDstatus = 2;
        return 0;
    }
    memset(lTrackStart, 0xff, sizeof(lTrackStart));
    for (i = nCDLowestTrack; i <= nCDHighestTrack; ++i) {
        GetTrackInfo(i, &loc, &attr);
        lTrackStart[i] = loc;
        if ((int)(unsigned char)(attr & 0x40)) {
            dataTracks++;
            lTrackStart[i] = -1;
        }
    }
    lTrackStart[nCDHighestTrack + 1] = total_time;
    if (dataTracks == nCDHighestTrack) {
        CDstatus = 8;
    } else {
        CDstatus = 4;
    }
    return 1;
}

void StartfadeCDaudio(void) {
    if (CDplaying()) {
        nLastVolumeSet = gMusicVolume;
    }
}

int StepFadeCDaudio(void) {
    if (!CDplaying()) {
    inactive:
        return 0;
    }
    if ((int)CDstatus != 4 || nLastVolumeSet <= 0) {
        goto inactive;
    }
    nLastVolumeSet -= 8;
    if (nLastVolumeSet <= 0) {
        nLastVolumeSet = 0;
    }
    SetVolume(nLastVolumeSet);
    if (nLastVolumeSet == 0) {
        StopAudio();
        SetVolume(nLastVolumeSet);
    }
    return 1;
}

int fadecdaudio(void) {
    StartfadeCDaudio();
    while ((short)StepFadeCDaudio() != 0) {
        WaitTicks(1);
    }
    return 1;
}

int playCDtrack(short track) {
    /* Restoring the volume can request playback again. */
    static short settingVolume = 0;
    unsigned long start, next;
    int seconds;
    if (settingVolume) {
        return 1;
    }
    if ((int)CDstatus != 4) {
        return 0;
    }
    if (track > nCDHighestTrack) {
        MonoOut("tracktoplay (%d) > highest track (%d)\n", track, nCDHighestTrack);
        return 0;
    }
    if (track < nCDLowestTrack) {
        MonoOut("tracktoplay (%d) < lowest track (%d)\n", track, nCDLowestTrack);
        return 0;
    }
    GetQChannelInfo();
    if (lTrackStart[track] == -1) {
        if ((int)++ErrorCount == 10) {
            CDstatus = 8;
        }
        MonoOut("CD track requested (%d) is a data track\n", track);
        return 0;
    }
    start = lTrackStart[track];
    next = lTrackStart[track + 1];
    seconds = (((next >> 16) & 255) * 60 + ((next >> 8) & 255)) + 1
            - (((start >> 16) & 255) * 60 + ((start >> 8) & 255));
    settingVolume = 1;
    setCDaudiovolume(gMusicVolume);
    settingVolume = 0;
    MonoOut("Calling PlayAudio...\n");
    if ((int)(unsigned short)(PlayAudio(start, Red2Sierra(next) - Red2Sierra(start)) & 0x8000)) {
        CDstatus = 2;
        return 0;
    }
    curtrack = track;
    nCDTrackLength = seconds + 1;
    return nCDTrackLength;
}

int CDplaying(void) {
    unsigned short status;
    if ((int)CDstatus != 4) {
#ifdef RELEASE_SEPT
        return 1;
#else
        return 0;
#endif
    }
    status = GetQChannelInfo();
    if ((int)(unsigned short)(status & 0x8000)) {
        CDstatus = 2;
    }
    return status & 0x0200;
}

int StopCD(void) {
    if ((int)CDstatus != 4) {
        return 0;
    }
    StopAudio();
    StopAudio();
    return 1;
}

int pauseCD(void) {
    if ((int)CDstatus != 4) {
        return 0;
    }
    if (CDplaying()) {
        StopAudio();
    }
    return 1;
}

int setCDaudiovolume(short vol) {
    short oldvol;
    if ((int)CDstatus == 1) {
        return 0;
    }
    CDplaying();
    oldvol = (short)GetVolume();
    SetVolume(vol);
    if (oldvol == 0 || vol == 0) {
        StopAudio();
        if (vol == 0) {
            return 1;
        }
    }
    if (oldvol == 0 && (int)lasttrack > -1) {
        playCDtrack(lasttrack);
    }
    return 1;
}
