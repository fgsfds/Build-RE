#include "ipxsock.h"

extern unsigned char transport;
extern short socket;
extern char mycompaddr[12];
extern char compaddr[16][12];
extern char *ecbget;

extern int keep_transport(int);
#pragma aux keep_transport = parm [eax] value [eax] modify exact [];

int set_network_socket(int port)
{
    int index;
    unsigned char low;

    if (keep_transport((unsigned char)transport) < 5) {
        socket = port;
        return 0;
    }

    /* Close both sockets. A failed open leaves the new socket selected
     * but keeps the old event and peer addresses. */
    ipx_socket(0, 1, 0, socket);
    socket = port;
    ipx_socket(0, 1, 0, (short)port);
    if (ipx_socket(255, 0, 0, socket) & 0xff)
        return -2;

    /* The first 48-byte block is the receiver. The sender fills in its
     * socket separately when preparing a packet. */
    mycompaddr[10] = socket;
    mycompaddr[11] = socket >> 8;
    ecbget[10] = mycompaddr[10];
    ecbget[11] = socket >> 8;
    low = socket;
    /* Keep the initial jump to the loop test. */
    index = 0;
    goto next;
    do {
        compaddr[index][10] = low;
        compaddr[index][11] = socket >> 8;
        ++index;
next:
        ;
    } while (index < 16);
    return 0;
}
