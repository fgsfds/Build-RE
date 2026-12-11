/* Adapted from Ken Silverman's ENGINE.C (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
/* Stereo page transition. */
extern long ylookup[],ydim,xdim,frameplace,numpages;
extern volatile long stereomode,activepage,visualpage,whiteband,blackband;
#pragma aux koutp = "out dx,al" parm [edx][eax] modify exact
#pragma aux kinp = "in al,dx" parm nomemory [edx] value [eax] modify exact [eax]
#pragma aux clearbuf = "rep stosd" parm [edi][ecx][eax] modify exact [edi ecx]
stereonextpage()
{
 koutp(0x70,0x0c);
 kinp(0x71);
 if((activepage&1)==0)
 {
  if(stereomode==1) {
   clearbuf(ylookup[ydim-1]+frameplace,xdim>>4,whiteband);
   clearbuf(ylookup[ydim-1]+frameplace+(xdim>>2),(xdim>>2)-(xdim>>4),blackband);
  }
  activepage++;
  setactivepage(activepage);
  return;
 }
 if(stereomode==1) {
  clearbuf(ylookup[ydim-1]+frameplace,(xdim>>2)-(xdim>>4),whiteband);
  clearbuf(ylookup[ydim-1]+frameplace+xdim-(xdim>>2),xdim>>4,blackband);
 }
 if(activepage<numpages-1) activepage++; else activepage=0;
 setactivepage(activepage);
 if(visualpage<numpages-2) visualpage+=2; else visualpage+=2-numpages;
}

