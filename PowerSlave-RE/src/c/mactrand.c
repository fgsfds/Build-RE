/*
Copyright (C) 1994-1995 Apogee Software, Ltd.

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

*/

/* PowerSlave MACT cursors. Use Apogee's published initializer directly.
 * See docs/APOGEE-RANDOM.md for provenance and the separate retail tails.
 */
#include <dos.h>
#include <_rt_rand.h>
#include "mactrand.h"

static unsigned long rndindex;
static unsigned long sndindex = 0;

int GetRandomNumberSeed(void) {
    struct dostime_t t;
    _dos_gettime(&t);
    return (t.minute * t.second * t.hsecond) % SIZE_OF_RANDOM_TABLE;
}

void InitializeRandomNumberGenerator(void) {
    rndindex = GetRandomNumberSeed();
    sndindex = GetRandomNumberSeed();
}

void SetRandomNumberIndex(unsigned long idx) {
    rndindex = idx;
}

unsigned long GetRandomNumberIndex(void) {
    return rndindex;
}

unsigned char GameRandom(void) {
    rndindex = (rndindex + 1) & (SIZE_OF_RANDOM_TABLE - 1);
    return RandomTable[rndindex];
}

unsigned char Random(void) {
    sndindex = (sndindex + 1) & (SIZE_OF_RANDOM_TABLE - 1);
    return RandomTable[sndindex];
}
