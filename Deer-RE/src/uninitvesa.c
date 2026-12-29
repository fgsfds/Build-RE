/* Adapted from Ken Silverman's VES2.H (1993-1997), distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */
extern long VESABuf_len,VESABuf_sel;
extern char vesachecked;
uninitvesa()
{
 VESABuf_len = 1024;
 VESABuf_sel = 0;
 vesachecked = 0;
}
