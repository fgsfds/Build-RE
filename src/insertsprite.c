/* Adapted from Ken Silverman's ENGINE.C (1993-1997), as distributed in
 * NBlood/Redneck-Rampage-RE revision 4109fb04260eaaddf9ccfcd5ef42bcd355b5f353.
 * See BUILDLIC.TXT and docs/EXACT-BUILD.md for source and license provenance. */

/* The TekWar and Witchaven ENGINE.OBJ wrappers share this call order.
 * Only the list owners depend on the sprite layout. */
long insertspritestat(short);
#pragma aux insertspritestat modify exact [eax]
long insertspritesect(short);
#pragma aux insertspritesect modify exact [eax]
long insertsprite(short sectnum, short statnum);
#pragma aux insertsprite modify exact [eax]
long insertsprite(short sectnum, short statnum)
{
	insertspritestat(statnum);
	return(insertspritesect(sectnum));
}
