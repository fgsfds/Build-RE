#ifndef PS_NET_H
#define PS_NET_H

#include "player.h"

extern void SendToNode(int node, int cmd, void *data, int len);
extern void SendACK(short node, int val);
extern void SendGoodbye(void);
extern void AbortNetworkPlay(void);
extern void ClearPlayerInput(PlayerInput *input);

#endif
