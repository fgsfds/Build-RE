// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Adapted from enginera/ENGINE.C in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

#define NULL ((void *)0)
#define MAXPALOOKUPS 256
#define min(a,b) (((a)<(b))?(a):(b))
#define max(a,b) (((a)>(b))?(a):(b))
#pragma aux mulscale10 =\
	"imul edx",\
	"shrd eax, edx, 10",\
	parm nomemory [eax][edx]\
	modify exact [eax edx]
typedef char palette_long_is_32[(sizeof(long)==4)?1:-1];
typedef char palette_char_is_unsigned[(((char)255)==255)?1:-1];
extern char paletteloaded,vidoption,permanentlock;
extern char palette[768];
extern const char palette_path[];
extern short numpalookups;
extern long globalpal;
extern char *palookup[256],*transluc,*globalpalwritten;
long kopen4load(const char *,long);
#pragma aux kopen4load modify exact [eax edx]
long kread(long,void *,long);
#pragma aux kread modify exact [eax ebx edx]
void kclose(long);
#pragma aux kclose modify exact [eax]
void *kmalloc(unsigned long);
#pragma aux kmalloc modify exact [eax]
void allocache(void *,long,void *);
#pragma aux allocache modify exact [eax ebx edx]
void setpalookupaddress(char *);
#pragma aux setpalookupaddress modify exact []
void fixtransluscence(char *);
#pragma aux fixtransluscence modify exact []
void initfastcolorlookup(long,long,long);
#pragma aux initfastcolorlookup modify exact [eax ebx edx]
void loadpalette(void);
#pragma aux loadpalette modify exact [eax]

void loadpalette(void)
{
	long i, j, k, dist, fil;
	char *ptr;

	if (paletteloaded != 0) return;
	if ((fil = kopen4load(palette_path,0)) == -1) return;

	kread(fil,palette,768);
	kread(fil,&numpalookups,2);

	if ((palookup[0] = (char *)kmalloc(numpalookups<<8)) == NULL)
		allocache(&palookup[0],numpalookups<<8,&permanentlock);
	if ((transluc = (char *)kmalloc(65536L)) == NULL)
		allocache(&transluc,65536,&permanentlock);

	globalpalwritten = palookup[0]; globalpal = 0;
	setpalookupaddress(globalpalwritten);

	fixtransluscence(transluc);

	kread(fil,palookup[globalpal],numpalookups<<8);
	kread(fil,transluc,65536);
	kclose(fil);

	initfastcolorlookup(30L,59L,11L);

	paletteloaded = 1;

	if (vidoption == 6)
	{
		for(k=0;k<MAXPALOOKUPS;k++)
			if (palookup[k] != NULL)
				for(i=0;i<256;i++)
				{
					dist = palette[i*3]*3+palette[i*3+1]*5+palette[i*3+2]*2;
					// FP_OFF is unsigned in the original flat-model headers.
					ptr = (char *)((unsigned)palookup[k]+i);
					for(j=0;j<32;j++)
						ptr[j<<8] = (char)min(max(mulscale10(dist,32-j),0),15);
				}

		if (transluc != NULL)
		{
			for(i=0;i<16;i++)
				for(j=0;j<16;j++)
					transluc[(i<<8)+j] = ((i+j+1)>>1);
		}
	}
}
