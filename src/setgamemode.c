// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Adapted from enginera/ENGINE.C in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#define NULL ((void *)0)
extern char *strcpy(char *,const char *);
#pragma aux strcpy modify exact [eax edx]
int printf(const char *,...);
void exit(int);
extern long qsetmode,xdim,ydim,ydimen;
#if __WATCOMC__ >= 1100
extern volatile long stereomode,activepage,visualpage;
#else
extern long stereomode,activepage,visualpage;
#endif
extern char vidoption,screenalloctype,*screen,kensmessage[128],permanentlock;
extern long frameplace,*horizlookup,*horizlookup2,horizycent,bytesperline,ylookup[];
extern long numpages,maxpages,oxyaspect,oxdimen,oviewingrange,searchx,searchy,halfxdimen;
extern char curbrightness,palette[768];
extern const char setgamemode_message[],setgamemode_nice_try[];
long getkensmessagecrc(long);
#pragma aux getkensmessagecrc = "xor eax,eax" "mov ecx,32" "beg: mov edx,dword ptr [ebx+ecx*4-4]" "ror edx,cl" "adc eax,edx" "bswap eax" "loop short beg" parm [ebx] modify exact [eax ebx ecx edx]
void setvmode(long);
#pragma aux setvmode = "int 0x10" parm [eax]
void *kmalloc(unsigned long);
#pragma aux kmalloc modify exact [eax]
void kfree(void *);
#pragma aux kfree modify exact [eax]
void *kkmalloc(unsigned long);
#pragma aux kkmalloc = "call kmalloc" parm [eax]
void kkfree(void *);
#pragma aux kkfree = "call kfree" parm [eax]
void setstereo(long);
#pragma aux setstereo modify exact [eax]
long setvesa(long,long);
#pragma aux setvesa modify exact [eax]
long setvlinebpl(long);
#pragma aux setvlinebpl parm [eax]
void setview(long,long,long,long);
#pragma aux setview modify exact [eax]
void clearallviews(long);
#pragma aux clearallviews modify exact [eax]
void setbrightness(char,char *);
#pragma aux setbrightness modify exact [eax]
void suckcache(long *);
#pragma aux suckcache modify exact [eax]
void allocache(long *,long,char *);
#pragma aux allocache modify exact [eax ebx edx]
#define min(a,b) ((a)<(b)?(a):(b))
#define max(a,b) ((a)>(b)?(a):(b))
#define FP_OFF(p) ((unsigned long)(p))
int setgamemode(char davidoption, long daxdim, long daydim)
{
	long i, j, k, ostereomode;

	if ((qsetmode == 200) && (vidoption == davidoption) && (xdim == daxdim) && (ydim == daydim))
		return(0);
	vidoption = davidoption; xdim = daxdim; ydim = daydim;

	strcpy(kensmessage,setgamemode_message);
	if (getkensmessagecrc(FP_OFF(kensmessage)) != 0x56c764d4)
		{ setvmode(0x3); printf(setgamemode_nice_try); exit(0); }

	ostereomode = stereomode; if (stereomode) setstereo(0L);

	activepage = visualpage = 0;
	switch(vidoption)
	{
		case 1: i = xdim*ydim; break;
		case 2: xdim = 320; ydim = 200; i = xdim*ydim; break;
		case 6: xdim = 320; ydim = 200; i = 131072; break;
		default: return(-1);
	}
	j = ydim*4*sizeof(long);  //Leave room for horizlookup&horizlookup2

	if (screen != NULL)
	{
		if (screenalloctype == 0) kkfree((void *)screen);
		if (screenalloctype == 1) suckcache((long *)screen);
		screen = NULL;
	}
	screenalloctype = 0;
	if ((screen = (char *)kkmalloc(i+(j<<1))) == NULL)
	{
		 allocache((long *)&screen,i+(j<<1),&permanentlock);
		 screenalloctype = 1;
	}

	frameplace = FP_OFF(screen);
	horizlookup = (long *)(frameplace+i);
	horizlookup2 = (long *)(frameplace+i+j);
	horizycent = ((ydim*4)>>1);

	switch(vidoption)
	{
		case 1:
				//bytesperline is set in this function
			if (setvesa(xdim,ydim) < 0) return(-1);
			break;
		case 2:
			horizycent = ((ydim*4)>>1);  //HACK for switching to this mode
		case 6:
			bytesperline = xdim;
			setvmode(0x13);
			break;
		default: return(-1);
	}

		//Force drawrooms to call dosetaspect & recalculate stuff
	oxyaspect = oxdimen = oviewingrange = -1;

	setvlinebpl(bytesperline);
	j = 0;
	for(i=0;i<=ydim;i++) ylookup[i] = j, j += bytesperline;

	numpages = 1;
	if (vidoption == 1) numpages = min(maxpages,8);

	setview(0L,0L,xdim-1,ydim-1);
	clearallviews(0L);
	setbrightness((char)curbrightness,(char *)&palette[0]);

	if (searchx < 0) { searchx = halfxdimen; searchy = (ydimen>>1); }

	if (ostereomode) setstereo(ostereomode);

	qsetmode = 200;
	return(0);
}
