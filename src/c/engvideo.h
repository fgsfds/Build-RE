// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
#ifndef ENGVIDEO_H
#define ENGVIDEO_H

/* The public flag and the DPMI frame immediately following it share
 * one base in the DOS symbols. Keep the frame at byte one. */
#pragma pack(1)
typedef struct {
    long edi, esi, ebp, reserved, ebx, edx, ecx, eax;
    unsigned short flags, es, ds, fs, gs, ip, cs, sp, ss;
} RealModeFrame;
typedef struct {
    unsigned char visible;
    RealModeFrame frame;
} VisibilityAndFrame;
#pragma pack()
typedef char CheckModeFrame[sizeof(RealModeFrame) == 50 ? 1 : -1];
typedef char CheckFrameArea[sizeof(VisibilityAndFrame) == 51 ? 1 : -1];
extern VisibilityAndFrame showinvisibility;

#endif
