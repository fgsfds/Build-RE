// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Rides Again source from NBlood/Redneck-Rampage-RE, enginera/PRAGMAS.H
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#ifndef RDH_BUFCOPY_H
#define RDH_BUFCOPY_H

void copybufbyte(const void *, void *, unsigned);
#pragma aux copybufbyte =\
    "cmp ecx,4",\
    "jae copy_dwords",\
    "test cl,1",\
    "jz copy_words",\
    "movsb",\
    "copy_words:",\
    "shr ecx,1",\
    "rep movsw",\
    "jmp copy_done",\
    "copy_dwords:",\
    "test edi,1",\
    "jz copy_aligned_word",\
    "movsb",\
    "dec ecx",\
    "copy_aligned_word:",\
    "test edi,2",\
    "jz copy_aligned_dword",\
    "movsw",\
    "sub ecx,2",\
    "copy_aligned_dword:",\
    "mov ebx,ecx",\
    "shr ecx,2",\
    "rep movsd",\
    "test bl,2",\
    "jz copy_last_byte",\
    "movsw",\
    "copy_last_byte:",\
    "test bl,1",\
    "jz copy_done",\
    "movsb",\
    "copy_done:",\
    parm [esi] [edi] [ecx] modify exact [eax ebx ecx esi edi];

#endif
