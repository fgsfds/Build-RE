/* Build Engine & Tools copyright (c) 1993-1997 Ken Silverman.
 * Modified for Fate. See ../engine/BUILDLIC.TXT.
 * Lot7P's IPX initialization uses the same register order. The DOS
 * driver takes the socket in DX and returns the status in AL. */
#ifndef FATE_IPXSOCK_H
#define FATE_IPXSOCK_H

extern unsigned ipx_socket(unsigned status, unsigned function, unsigned flags, unsigned port);
#pragma aux ipx_socket = "int 7ah" parm [eax] [ebx] [ecx] [edx] \
    value [eax] modify exact [eax ebx ecx edx];

#endif
