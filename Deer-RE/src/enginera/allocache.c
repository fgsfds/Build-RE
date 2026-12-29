// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Adapted from enginera/CACHE1D.C in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#define MAXCACHEOBJECTS 9216
typedef struct {long *hand,leng;char *lock;} cactype;
typedef char cache_descriptor_is_12[(sizeof(cactype)==12)?1:-1];
extern cactype cac[];
extern long cachesize,cachestart,cacnum,cachecount,lockrecip[];
extern char zerochar;
extern char cache_size_format[],cache_request_format[],cache_too_big[],cache_zero_lock[],cache_all_locked[],cache_too_many[];
int __cdecl cache_printf(const char *,...);
#pragma aux (__cdecl) cache_printf modify exact [eax]
void cache_report(char *);
#pragma aux cache_report modify exact [eax]

#include "copybufbyte.h"

long cache_high_product(long,long);
#pragma aux cache_high_product = "imul edx" parm nomemory [eax] [edx] modify exact [eax edx] value [edx]

void allocache(long *newhandle, long newbytes, char *newlockptr)
{
	long i, z, zz, bestz, daval, bestval, besto, o1, o2, sucklen, suckz;

	newbytes = ((newbytes+15)&0xfffffff0);

	if ((unsigned)newbytes > (unsigned)cachesize)
	{
		cache_printf(cache_size_format,cachesize);
		cache_printf(cache_request_format,newhandle,newbytes,*newlockptr);
		cache_report(cache_too_big);
	}

	if (*newlockptr == 0)
	{
		cache_report(cache_zero_lock);
	}

	// Prefer an unlocked span with the lowest eviction cost.
	bestval = 0x7fffffff; o1 = cachesize;
	for(z=cacnum-1;z>=0;z--)
	{
		o1 -= cac[z].leng;
		o2 = o1+newbytes; if (o2 > cachesize) continue;

		daval = 0;
		for(i=o1,zz=z;i<o2;i+=cac[zz++].leng)
		{
			if (*cac[zz].lock == 0) continue;
			if (*cac[zz].lock >= 200) { daval = 0x7fffffff; break; }
			daval += cache_high_product(cac[zz].leng+65536,lockrecip[*cac[zz].lock]);
			if (daval >= bestval) break;
		}
		if (daval < bestval)
		{
			bestval = daval; besto = o1; bestz = z;
			if (bestval == 0) break;
		}
	}

	if (bestval == 0x7fffffff)
		cache_report(cache_all_locked);

	// Release the handles in the selected span.
	for(sucklen=-newbytes,suckz=bestz;sucklen<0;sucklen+=cac[suckz++].leng)
		if (*cac[suckz].lock) *cac[suckz].hand = 0;

	// Collapse the released blocks into the new allocation.
	suckz -= (bestz+1); cacnum -= suckz;
	copybufbyte(&cac[bestz+suckz],&cac[bestz],(cacnum-bestz)*sizeof(cactype));
	cac[bestz].hand = newhandle; *newhandle = cachestart+besto;
	cac[bestz].leng = newbytes;
	cac[bestz].lock = newlockptr;
	cachecount++;

	// Coalesce trailing space with the next block when it is free.
	if (sucklen <= 0) return;

	bestz++;
	if (bestz == cacnum)
	{
		cacnum++; if (cacnum > MAXCACHEOBJECTS) cache_report(cache_too_many);
		cac[bestz].leng = sucklen;
		cac[bestz].lock = &zerochar;
		return;
	}

	if (*cac[bestz].lock == 0) { cac[bestz].leng += sucklen; return; }

	cacnum++; if (cacnum > MAXCACHEOBJECTS) cache_report(cache_too_many);
	for(z=cacnum-1;z>bestz;z--) cac[z] = cac[z-1];
	cac[bestz].leng = sucklen;
	cac[bestz].lock = &zerochar;
}
