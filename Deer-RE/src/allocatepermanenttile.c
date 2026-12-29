// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Adapted from enginera/ENGINE.C in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#define MAXTILES 9216
#define SEEK_CUR 1
#define tile_size(a,i) ((*(long *)((char *)&a[i]-2))>>16)
typedef char tile_long_is_32[(sizeof(long)==4)?1:-1];
typedef char tile_char_is_unsigned[(((char)255)==255)?1:-1];
extern short tilesizx[MAXTILES],tilesizy[MAXTILES];
extern char tilefilenum[MAXTILES],walock[MAXTILES],picsiz[MAXTILES];
extern long waloff[MAXTILES],tilefileoffs[MAXTILES],picanm[MAXTILES],pow2long[];
extern long artfil,artfilnum,artfilplc;
extern char artfilename[20],cachedebug;
extern const char tile_debug_format[];
void kclose(long);
#pragma aux kclose modify exact [eax]
long kopen4load(const char *,long);
#pragma aux kopen4load modify exact [eax edx]
long kread(long,void *,long);
#pragma aux kread modify exact [eax ebx edx]
long klseek(long,long,long);
#pragma aux klseek modify exact [eax ebx edx]
void allocache(void *,long,void *);
#pragma aux allocache modify exact [eax ebx edx]
void faketimerhandler(void);
#pragma aux faketimerhandler modify exact [eax]
int __cdecl tile_printf(const char *,...);
#pragma aux (__cdecl) tile_printf modify exact [eax]
long allocatepermanenttile(short,long,long);
#pragma aux allocatepermanenttile modify exact [eax ebx edx]
long allocatepermanenttile(short tilenume, long xsiz, long ysiz)
{
	long i, j, x, y, dasiz;

	if ((xsiz <= 0) || (ysiz <= 0) || ((unsigned)tilenume >= (unsigned)MAXTILES))
		return(0);

	dasiz = xsiz*ysiz;

	walock[tilenume] = 255;
	allocache(&waloff[tilenume],dasiz,&walock[tilenume]);

	tilesizx[tilenume] = xsiz;
	tilesizy[tilenume] = ysiz;
	picanm[tilenume] = 0;

#if __WATCOMC__ >= 1100
	j = 15; while ((j > 1) && (pow2long[j] > xsiz)) j--;
	picsiz[tilenume] = (char)j;
	j = 15; while ((j > 1) && (pow2long[j] > ysiz)) j--;
#else
	j = 15; while (pow2long[j] > xsiz) { --j; if(j<=1) break; }
	picsiz[tilenume] = ((char)j);
	j = 15; while (pow2long[j] > ysiz) { --j; if(j<=1) break; }
#endif
	picsiz[tilenume] += ((char)(j<<4));

	return(waloff[tilenume]);
}
