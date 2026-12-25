// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Adapted from enginera/CACHE1D.C in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

typedef struct {long *hand,leng;char *lock;} cactype;
typedef char cache_record_size_check[sizeof(cactype)==12?1:-1];
extern cactype cac[];
extern long cacnum,numgroupfiles;
extern char zerochar;
extern long groupfil[];
extern char *gfilelist[];
extern long *gfileoffs[];
void cache_free(void *);
#pragma aux cache_free modify exact [eax]
int cache_close(long);
#pragma aux cache_close modify exact [eax]
void uninitgroupfile(void);
#pragma aux uninitgroupfile modify exact [eax]

void uninitgroupfile(void) {
 long i;
#if __WATCOMC__ >= 1100
 for(i=numgroupfiles-1;i>=0;i--)
#else
 for(i=numgroupfiles;--i>=0;)
#endif
 if(groupfil[i]!=-1) {
  cache_free(gfilelist[i]);cache_free(gfileoffs[i]);cache_close(groupfil[i]);groupfil[i]=-1;
 }
}
