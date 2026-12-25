// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// Adapted from enginera/ENGINE.C in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.

typedef char tile_view_long_is_32[(sizeof(long)==4)?1:-1];
typedef char tile_view_char_is_unsigned[(((char)255)==255)?1:-1];
extern short tilesizx[],tilesizy[],startumost[],startdmost[],bakumost[],bakdmost[];
extern long setviewcnt,bakxsiz[4],bakysiz[4],bakvidoption[4],bakframeplace[4];
extern long bakwindowx1[4],bakwindowy1[4],bakwindowx2[4],bakwindowy2[4];
extern long frameplace,waloff[],windowx1,windowx2,windowy1,windowy2,ylookup[];
extern char vidoption;

#include "copybufbyte.h"

void setview(long,long,long,long);
#pragma aux setview modify exact [eax ebx ecx edx]
void setaspect(long,long);
#pragma aux setaspect modify exact [eax edx]
void setvlinebpl(long);
#pragma aux setvlinebpl modify exact []

void setviewtotile(short tilenume, long xsiz, long ysiz)
{
	long i, j;

	// The projection uses the tile height as its scanline stride.
	tilesizx[tilenume] = xsiz; tilesizy[tilenume] = ysiz;
	bakxsiz[setviewcnt] = xsiz; bakysiz[setviewcnt] = ysiz;
	bakvidoption[setviewcnt] = vidoption; vidoption = 2;
	bakframeplace[setviewcnt] = frameplace; frameplace = waloff[tilenume];
	bakwindowx1[setviewcnt] = windowx1; bakwindowy1[setviewcnt] = windowy1;
	bakwindowx2[setviewcnt] = windowx2; bakwindowy2[setviewcnt] = windowy2;
	copybufbyte(&startumost[windowx1],&bakumost[windowx1],(windowx2-windowx1+1)*sizeof(bakumost[0]));
	copybufbyte(&startdmost[windowx1],&bakdmost[windowx1],(windowx2-windowx1+1)*sizeof(bakdmost[0]));
	setview(0,0,ysiz-1,xsiz-1);
	setaspect(65536,65536);
	j = 0; for(i=0;i<=xsiz;i++) { ylookup[i] = j, j += ysiz; }
	setvlinebpl(ysiz);
	setviewcnt++;
}
