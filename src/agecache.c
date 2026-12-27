/* Adapted from Ken Silverman's CACHE1D.C (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
#include "CACHE.H"

extern long cachestart,cachesize,agecount;
extern char zerochar;
extern long lockrecip[];
void agecache(void);
#pragma aux agecache modify exact [eax]

void agecache(void) {
 long cnt;char ch;
 if(agecount>=cacnum) goto initial_reset;
start: cnt=cacnum>>4;
loop: if(cnt<0) return;
 ch=*cac[agecount].lock;if(((ch-2)&255)<198) goto decrement_lock;
next: agecount--;if(agecount<0) goto reset;
count: cnt--;goto loop;
initial_reset: agecount=cacnum-1;goto start;
decrement_lock: *cac[agecount].lock=ch-1;goto next;
reset: agecount=cacnum-1;goto count;
}
