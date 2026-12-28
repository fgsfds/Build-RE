#include "ipxsock.h"

/* Stop serial play or close the IPX socket for the active transport. */
extern short socket;
extern void shutdown_serial_network(void);
#pragma aux shutdown_serial_network modify exact [eax];
extern void close_ipx_socket(void);

void uninitmultiplayers(void)
{
    if (numplayers <= 0)
        return;
    if ((int)transport >= 1 && (int)transport <= 4)
        shutdown_serial_network();
    if ((int)transport >= 5)
        close_ipx_socket();
}

/* DOS IPX close uses AH=0, BX=1 and the socket in DX. Watcom emits
 * the register saves and lets the active path fall into this function. */
void close_ipx_socket(void)
{
    ipx_socket(0L,1L,0L,(long)socket);
}
