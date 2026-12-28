/* "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman.
 * Ken Silverman's official web site: http://www.advsys.net/ken
 * Modified for Fate. See ../engine/BUILDLIC.TXT for license information.
 *
 * Copy count doublewords. TekWar (TEKGAME.C) and Witchaven (GAME.C)
 * leave the clobbers implicit. The later Build PRAGMAS.H lists the
 * three changed registers. Both forms matter to Watcom's scheduler. */
#ifndef FATE_COPYBUF_H
#define FATE_COPYBUF_H
extern void copybuf(const void *source, void *destination, unsigned count);
#ifdef COPYBUF_DEFAULT_CLOBBERS
#pragma aux copybuf = "rep movsd" parm [esi][edi][ecx];
#else
#pragma aux copybuf = "rep movsd" parm [esi][edi][ecx] modify exact [ecx esi edi];
#endif
#endif
