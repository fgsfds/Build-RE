// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
// From enginera/ENGINE.C and PRAGMAS.H in NBlood/Redneck-Rampage-RE
// revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.


extern volatile long visualpage;
extern volatile char overtbits, laststereoint;
void setvisualpage(long);
#include "vga_io.h"

void __interrupt stereohandler1(void)
{
	/* Clear the vertical retrace flag. */
	if (kinp(0x3c2)&128)
	{
		koutpw(0x3d4,((long)(overtbits)<<8)+0x11);
		koutp(0x3d5,overtbits+16);
		laststereoint = 0;
	}
	if (laststereoint == 1)
	{
		visualpage ^= 1;
		setvisualpage(visualpage|0x80000000);  //0x80000000 to ignore qlimitrate
	}
	laststereoint++;
	koutp(0x70,0xc); kinp(0x71);
	koutp(0xa0,0x20);
	koutp(0x20,0x20);
}
