// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// From enginera/VES2.H in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#ifndef VESREGS_H
#define VESREGS_H

/* DPMI 0300h requires an unpadded 50-byte real-mode call structure. */
#pragma pack(push, 1)
struct _RMWORDREGS { unsigned short ax, bx, cx, dx, si, di, cflag; };
struct _RMBYTEREGS { unsigned char al, ah, bl, bh, cl, ch, dl, dh; };
typedef union { struct _RMWORDREGS x; struct _RMBYTEREGS h; } RMREGS;
typedef struct { unsigned short es, cs, ss, ds; } RMSREGS;

typedef struct
{
	long edi, esi, ebp, reserved, ebx, edx, ecx, eax;
	short flags, es, ds, fs, gs, ip, cs, sp, ss;
} _RMREGS;
#pragma pack(pop)

/* Watcom int386x uses 32-bit slots, including the word and byte views. */
union REGS {
	struct { unsigned eax, ebx, ecx, edx, esi, edi, cflag; } x;
	struct {
		unsigned short ax, pad0, bx, pad1, cx, pad2;
		unsigned short dx, pad3, si, pad4, di, pad5;
		unsigned cflag;
	} w;
	struct {
		unsigned char al, ah;
		unsigned short pad0;
		unsigned char bl, bh;
	} h;
};

struct SREGS { unsigned short es, cs, ss, ds, fs, gs; };
extern short ods, oes, oss;
void *memset(void *, int, unsigned);
void segread(struct SREGS *);
int int386x(int, const union REGS *, union REGS *, struct SREGS *);

typedef char real_mode_frame_size[(sizeof(_RMREGS) == 50) ? 1 : -1];
typedef char pm_register_size[(sizeof(union REGS) == 28) ? 1 : -1];
typedef char pm_segments_size[(sizeof(struct SREGS) == 12) ? 1 : -1];

/* The DPMI call can change the segment registers. Keep these six transfers
 * in precisely the order used by the engine's VESA interface. */
#pragma aux backupsegs =\
	"mov ods, ds",\
	"mov oes, es",\
	"mov oss, ss",\
	modify [eax]

#pragma aux restoresegs =\
	"mov ds, ods",\
	"mov es, oes",\
	"mov ss, oss",\
	modify [eax]

#endif
