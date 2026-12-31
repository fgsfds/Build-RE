#ifndef EPB_GAME_STARTS_H
#define EPB_GAME_STARTS_H

#pragma pack(push, 1)
struct Start {
    long ox, oy, oz;
    short oa, os;
};
#pragma pack(pop)
typedef char start_size[sizeof(struct Start) == 16 ? 1 : -1];
extern struct Start po[];
extern unsigned char numplayersprites;

#endif
