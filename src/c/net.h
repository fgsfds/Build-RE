#ifndef PS_NET_H
#define PS_NET_H

#include "player.h"

extern int SendToNode(short node, short cmd, void *data, short len);
extern void SendACK(short node, int val);
#ifdef RELEASE_SEPT
extern void SendGoodbye(short node);
#else
extern void SendGoodbye(void);
#endif
extern void AbortNetworkPlay(void);

/* These callers load EAX and EDX, even though the separate MonoOut
 * implementation declares a stack-based variable argument list. */
extern int NetMono(const char *);
#pragma aux NetMono "MonoOut_";
extern int NetMonoValue(const char *, int);
#pragma aux NetMonoValue "MonoOut_";

extern short GetChecksum(unsigned char *data, short len);
extern short InitNet(int unused, short nodes);
extern void UnInitNet(void);
extern void DumpRecData(void);
extern void DumpHexData(unsigned char *data, short len);
#ifdef RELEASE_SEPT
extern short GetPacket(void *data, short capacity);
#else
extern void ClearPlayerInput(PlayerInput *input);
extern short MyGetPacket(void *data, short capacity);
extern void GetExtraPackets(void);
extern void ResetCommTimeout(void);
extern int IncrementPacketProbs(void);
#endif

#endif
