#ifndef PS_CHANNEL_H
#define PS_CHANNEL_H

typedef struct {
    short run, next, value, flags;
} RunChannel;

typedef char RunChannelSize[sizeof(RunChannel) == 8 ? 1 : -1];

extern RunChannel channel[4096];
extern void ChangeChannel(short nChannel, short nVal);

#endif
