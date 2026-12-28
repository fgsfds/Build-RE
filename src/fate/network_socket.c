#include "ipxsock.h"

typedef struct {
    char padding[10];
    unsigned char socket_low, socket_high;
} IpxEventPrefix;
typedef char IpxEventSize[sizeof(IpxEventPrefix) == 12 ? 1 : -1];

extern unsigned char transport;
extern short socket;
extern char mycompaddr[12];
extern char compaddr[16][12];
extern IpxEventPrefix *ipx_send_event;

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

    ipx_socket(0, 1, 0, socket);
    socket = port;
    ipx_socket(0, 1, 0, (short)port);
    if (ipx_socket(255, 0, 0, socket) & 0xff)
        return -2;

    /* Update the event block and every stored peer address. */
    mycompaddr[10] = socket;
    mycompaddr[11] = socket >> 8;
    ipx_send_event->socket_low = mycompaddr[10];
    ipx_send_event->socket_high = socket >> 8;
    low = socket;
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
