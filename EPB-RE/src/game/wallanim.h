#ifndef EPB_GAME_WALLANIM_H
#define EPB_GAME_WALLANIM_H

#define W_FORCEFIELD 663

#pragma pack(push, 1)
struct AnimatedWall {
    short wallnum;
    long tag;
};
#pragma pack(pop)
typedef char animwall_size[sizeof(struct AnimatedWall) == 6 ? 1 : -1];

extern struct AnimatedWall animwall[];
extern short numanimwalls;

#endif
