// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
// Adapted from NBlood/Redneck-Rampage-RE enginera/MMULTI.C for Deer.
// Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/enginera/MMULTI.C

#include "MMULTI.H"

void copy_words(const void *, void *, unsigned);
#pragma aux copy_words = "rep movsd" parm [esi] [edi] [ecx] modify exact [esi edi ecx];

void generic_multi_function(long other, char *buffer, long length, long command)
{
    if (numplayers < 2)
        return;
    gcom->command = command;
    gcom->numbytes = length < PACKET_BUFFER_SIZE ? length : PACKET_BUFFER_SIZE;
    /* The driver copies complete dwords. The caller supplies any trailing bytes. */
    copy_words(buffer, gcom->buffer, (gcom->numbytes + 3) >> 2);
    gcom->other = other + 1;
    int386(gcom->intnum, &regs, &regs);
}
