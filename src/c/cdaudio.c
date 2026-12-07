#include <dos.h>
#include <string.h>
#pragma intrinsic(_fmemset)

typedef struct {
    unsigned char __far *ptr;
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

extern void WaitTicks(int ticks);
int StepFadeCDaudio(void);
int CDplaying(void);
int SetVolume(int vol);
extern int GetQChannelInfo(void);
int GetTrackInfo(int track, unsigned long *loc, unsigned char *attr);
extern void playCDtrack(int track);
extern int CheckCD(void);

extern short gMusicVolume;
extern short nLastVolumeSet;
extern short CDunit;
extern unsigned long dossegment;
extern CD_CMD cmd;
extern short curtrack;
extern short lasttrack;
extern short CDstatus;
extern unsigned long selector;
extern int nCDHighestTrack;
extern unsigned long selectorb;
extern unsigned long dossegmentb;

void StartfadeCDaudio(void) {
    if (CDplaying()) {
        nLastVolumeSet = gMusicVolume;
    }
}

int fadecdaudio(void) {
    StartfadeCDaudio();
    while ((short)StepFadeCDaudio() != 0) {
        WaitTicks(1);
    }
    return 1;
}

int CDRomdrivecheck(unsigned short drive) {
    union REGS regs;
    regs.w.ax = 0x150b;
    regs.w.bx = 0;
    regs.w.cx = drive;
    int386(0x2f, &regs, &regs);
    if (regs.w.bx == 0xadad) {
        return regs.w.ax != 0;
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
    cmd.regs.h.bh = 0;
    cmd.regs.w.cx = 0;
    cmd.regs.w.ax = 0x300;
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

int ResumeAudio(void) {
    _fmemset(cmd.ptr, 0, 0x1a);
    cmd.ptr[0] = 0x16;
    cmd.ptr[1] = 0;
    cmd.ptr[2] = 0x88;
    CallDevice();
    return *(unsigned short __far *)(cmd.ptr + 3);
}

int StopAudio(void) {
    _fmemset(cmd.ptr, 0, 0x1a);
    cmd.ptr[0] = 0x0d;
    cmd.ptr[1] = 0;
    cmd.ptr[2] = 0x85;
    CallDevice();
    if (curtrack >= 0) {
        lasttrack = curtrack;
    }
    curtrack = -1;
    return *(unsigned short __far *)(cmd.ptr + 3);
}

unsigned long Red2Sierra(unsigned long red) {
    unsigned char m = (unsigned char)((red >> 16) & 0xff);
    unsigned char s = (unsigned char)((red >> 8) & 0xff);
    unsigned char f = (unsigned char)(red & 0xff);
    return (unsigned long)m * 4500 + (unsigned long)s * 75 + (unsigned long)f - 150;
}

int StepFadeCDaudio(void) {
    if (!CDplaying() || CDstatus != 4 || nLastVolumeSet <= 0) {
        return 0;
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

int CDplaying(void) {
    int status;
    if (CDstatus != 4) {
        return 0;
    }
    status = GetQChannelInfo();
    if (status & 0x8000) {
        CDstatus = 2;
    }
    return status & 0x0200;
}

int StopCD(void) {
    if (CDstatus != 4) {
        return 0;
    }
    StopAudio();
    StopAudio();
    return 1;
}

int pauseCD(void) {
    if (CDstatus != 4) {
        return 0;
    }
    if (CDplaying()) {
        StopAudio();
    }
    return 1;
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

int DataTrackOnCD(void) {
    unsigned long loc;
    unsigned char attr;
    int i;
    int count = 0;
    for (i = 0; i < nCDHighestTrack + 1; i++) {
        GetTrackInfo(i, &loc, &attr);
        if (attr & 0x40) {
            count++;
        }
    }
    return count;
}

int setCDaudiovolume(short vol) {
    short oldvol;
    if (CDstatus == 1) {
        return 0;
    }
    CDplaying();
    oldvol = (short)GetVolume();
    SetVolume(vol);
    if (oldvol == 0 || vol == 0) {
        StopAudio();
    }
    if (vol != 0 && oldvol == 0) {
        if (lasttrack > -1) {
            playCDtrack(lasttrack);
        }
    }
    return 1;
}

unsigned long GetCDDeviceStatus(void) {
    unsigned char __far *p = MK_FP(selectorb, 0);
    _fmemset(cmd.ptr, 0, 0x1a);
    _fmemset(p, 0, 5);
    cmd.ptr[0] = 0x1a;
    cmd.ptr[1] = 0;
    cmd.ptr[2] = 3;
    cmd.ptr[0xd] = 0;
    *(unsigned long __far *)(cmd.ptr + 0xe) = dossegmentb;
    *(unsigned short __far *)(cmd.ptr + 0x12) = 5;
    *(unsigned short __far *)(cmd.ptr + 0x14) = 0;
    *(unsigned long __far *)(cmd.ptr + 0x16) = 0;
    p[0] = 6;
    CallDevice();
    return *(unsigned long __far *)(p + 1);
}

int SetVolume(int vol) {
    unsigned char __far *p = MK_FP(selectorb, 0);
    _fmemset(cmd.ptr, 0, 0x1a);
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
    cmd.ptr[0] = 0x1a;
    cmd.ptr[2] = 0xc;
    cmd.ptr[1] = 0;
    *(unsigned long __far *)(cmd.ptr + 0xe) = dossegmentb;
    *(unsigned short __far *)(cmd.ptr + 0x12) = 9;
    CallDevice();
    return *(unsigned short __far *)(cmd.ptr + 3);
}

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

int GetTrackInfo(int track, unsigned long *loc, unsigned char *attr) {
    unsigned char __far *p = MK_FP(selectorb, 0);
    _fmemset(cmd.ptr, 0, 0x1a);
    _fmemset(p, 0, 7);
    cmd.ptr[0] = 0x1a;
    cmd.ptr[1] = 0;
    cmd.ptr[2] = 3;
    cmd.ptr[0xd] = 0;
    *(unsigned long __far *)(cmd.ptr + 0xe) = dossegmentb;
    *(unsigned short __far *)(cmd.ptr + 0x12) = 7;
    *(unsigned short __far *)(cmd.ptr + 0x14) = 0;
    *(unsigned long __far *)(cmd.ptr + 0x16) = 0;
    p[0] = 0xb;
    p[1] = (unsigned char)track;
    CallDevice();
    *loc = *(unsigned long __far *)(p + 2);
    *attr = p[6];
    return *(unsigned short __far *)(cmd.ptr + 3);
}

int initcdaudio(void) {
    union REGS regs;
    if (!check_mscdex()) {
        CDstatus = 1;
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
