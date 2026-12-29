// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Adapted from enginera/CACHE1D.C in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

extern unsigned char filegrp[];
extern long filehan[],filepos[],groupfil[],groupfilpos[],gnumfiles[];
extern long *gfileoffs[];
long cache_read(long,void *,long);
#pragma aux cache_read modify exact [eax ebx edx]
long cache_lseek(long,long,long);
#pragma aux cache_lseek modify exact [eax ebx edx]
long cache_min(long,long);
#pragma aux cache_min modify exact [eax]
#define SEEK_SET 0
#define SEEK_CUR 1
#define SEEK_END 2
#define min cache_min
#define read cache_read
#define lseek cache_lseek
long kread(long handle, void *buffer, long leng);
#pragma aux kread modify exact [eax ebx edx]
long kread(long handle, void *buffer, long leng)
{
#if __WATCOMC__ >= 1100
	long i, j, filenum, groupnum;
#else
	long groupnum, filenum, j, i;
#endif

	filenum = filehan[handle];
	groupnum = filegrp[handle];
#if __WATCOMC__ >= 1100
	if (groupnum == 255) return read(filenum,buffer,leng);
#else
	if (groupnum == 255) goto native_file;
#endif

	if (groupfil[groupnum] != -1)
	{
		i = gfileoffs[groupnum][filenum]+filepos[handle];
		if (i != groupfilpos[groupnum])
		{
			lseek(groupfil[groupnum],i+((gnumfiles[groupnum]+1)<<4),SEEK_SET);
			groupfilpos[groupnum] = i;
		}
		leng = min(leng,(gfileoffs[groupnum][filenum+1]-gfileoffs[groupnum][filenum])-filepos[handle]);
		leng = read(groupfil[groupnum],buffer,leng);
		filepos[handle] += leng;
		groupfilpos[groupnum] += leng;
		return(leng);
	}

	return(0);
#if __WATCOMC__ < 1100
native_file: return read(filenum,buffer,leng);
#endif
}
