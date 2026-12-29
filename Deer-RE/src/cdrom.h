/*
 * Adapted from NBlood/Redneck-Rampage-RE dpmi.c, helpers.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/dpmi.c
 */
#ifndef RDH_CDROM_H
#define RDH_CDROM_H

#include "DPMIREG.H"

void *memset(void *, int, unsigned);
#pragma aux memset modify exact [eax edx ebx]
void segread(struct segments *);
#pragma aux segread modify exact [eax]
int int386(int, union registers *, union registers *);
#pragma aux int386 modify exact [eax ebx edx]
int int386x(int, union registers *, union registers *, struct segments *);
#pragma aux int386x modify exact [eax ebx ecx edx]
extern unsigned short cd_dos_offset, cd_dos_selector, cd_dos_segment;
extern int cd_available;
extern struct real_request cd_request;
extern unsigned char cd_drives[26];
extern char cd_name[], cd_prompt1[], cd_prompt2[], cd_prompt3[], cd_prompt4[],
    cd_prompt_end[];
void cd_real_interrupt(short, struct real_request *);
#pragma aux cd_real_interrupt modify exact [eax edx]
void __far *cd_allocate_dos(short);
#pragma aux cd_allocate_dos modify exact [eax edx]
void cd_free_dos(void);
#pragma aux cd_free_dos modify exact [eax]
int detect_cdrom(void);
#pragma aux detect_cdrom modify exact [eax]
int is_cd_drive(unsigned short);
#pragma aux is_cd_drive modify exact [eax]
int enumerate_cd_drives(void);
#pragma aux enumerate_cd_drives modify exact [eax]
int find_cd_file(const char *);
#pragma aux find_cd_file modify exact [eax]
void _dos_getdrive(int *);
#pragma aux _dos_getdrive modify exact [eax]
void _dos_setdrive(int, int *);
#pragma aux _dos_setdrive modify exact [eax]
int open(const char *, int, ...);
#pragma aux open modify exact [eax]
int close(int);
#pragma aux close modify exact [eax]
int kbhit(void);
#pragma aux kbhit modify exact [eax]
int getch(void);
#pragma aux getch modify exact [eax]
int flushall(void);
#pragma aux flushall modify exact [eax]
int printf(const char *, ...);
#pragma aux printf modify exact [eax]
void __pascal enable_runtime_handler(unsigned);
#pragma aux (__pascal) enable_runtime_handler modify exact [eax ebx ecx edx]
void cd_error_handler(void);

#endif
