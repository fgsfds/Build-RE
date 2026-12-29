/* Adapted from Ken Silverman's CACHE1D.C (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
#include "CACHE.H"

extern long cachestart,cachesize,agecount;
extern char zerochar;
extern long lockrecip[];
void initcache(long dacachestart,long dacachesize);
#pragma aux initcache modify exact [eax edx]

void initcache(long dacachestart,long dacachesize) {
 long i=1;do {lockrecip[i]=(1<<28)/(200-i);i++;} while(i<200);
 cachestart=dacachestart;cachesize=dacachesize;cac[0].leng=cachesize;cac[0].lock=&zerochar;cacnum=1;
}
