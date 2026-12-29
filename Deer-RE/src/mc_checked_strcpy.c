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
/* MemCheck operation 0x17. Callers pass the destination capacity, file and line. */
typedef unsigned uint32;
struct mc_allocation;
void __pascal mc_set_location(const char *, uint32, uint32);
void __pascal mc_enter(unsigned char);
unsigned char mc_slow_active(void);
#pragma aux mc_slow_active value [al] modify exact [eax]
uint32 __pascal mc_check_small_pointer(uint32, const char *, uint32);
uint32 __pascal mc_check_buffers(uint32, uint32, uint32, uint32, uint32, struct mc_allocation *);
uint32 mc_string_length(const char *);
#pragma aux mc_string_length modify exact [eax ecx edx]
char *runtime_strcpy(char *, const char *);
#pragma aux runtime_strcpy modify exact [eax ecx edx]
void mc_leave(void);
#pragma aux mc_leave modify exact [eax ebx ecx edx]
extern char *mc_source_role;

char *mc_checked_strcpy(char *, const char *, uint32, const char *, uint32);
#pragma aux mc_checked_strcpy parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]

char *mc_checked_strcpy(char *dest, const char *src, uint32 capacity, const char *file, uint32 line)
{
    char *result;
    mc_set_location(file, line, capacity);
    mc_enter(0x17);
    if (mc_slow_active() && mc_check_small_pointer((uint32)src, mc_source_role, 0) == 0)
        mc_check_buffers((uint32)dest, (uint32)src, mc_string_length(src) + 1, 4, 0x8017, 0);
    result = runtime_strcpy(dest, src);
    mc_leave();
    return result;
}
