// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Rides Again source from NBlood/Redneck-Rampage-RE, enginera/PRAGMAS.H
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#ifndef RDH_BUFCLEAR_H
#define RDH_BUFCLEAR_H

void clearbuf(void *, long, long);
void clearbufbyte(void *, long, long);
#pragma aux clearbuf =\
   "rep stosd",\
   parm [edi][ecx][eax]\
   modify exact [edi ecx];

#pragma aux clearbufbyte =\
   "cmp ecx, 4",\
   "jae longcopy",\
   "test cl, 1",\
   "jz preskip",\
   "stosb",\
   "preskip: shr ecx, 1",\
   "rep stosw",\
   "jmp endit",\
   "longcopy: test edi, 1",\
   "jz skip1",\
   "stosb",\
   "dec ecx",\
   "skip1: test edi, 2",\
   "jz skip2",\
   "stosw",\
   "sub ecx, 2",\
   "skip2: mov ebx, ecx",\
   "shr ecx, 2",\
   "rep stosd",\
   "test bl, 2",\
   "jz skip3",\
   "stosw",\
   "skip3: test bl, 1",\
   "jz endit",\
   "stosb",\
   "endit:",\
   parm [edi][ecx][eax]\
   modify [ebx];

#endif
