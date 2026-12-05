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
extern void SetVolume(int vol);
extern int GetQChannelInfo(void);

extern short gMusicVolume;
extern short nLastVolumeSet;
extern short CDunit;
extern unsigned short dossegment;
extern CD_CMD cmd;
extern short curtrack;
extern short lasttrack;
extern short CDstatus;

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
