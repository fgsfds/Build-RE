#ifndef PS_HUD_H
#define PS_HUD_H

typedef struct {
    short nSeq;
    short nFrame;
    short nPage;
    signed char nPrevAnim;
    signed char nNextAnim;
} StatusAnimEntry;

typedef char StatusAnimSize[sizeof(StatusAnimEntry) == 8 ? 1 : -1];

/* The seven sequence words and eight cached scores are followed by
 * eight unaligned dword deadlines in the same 62-byte contribution. */
#pragma pack(1)
typedef struct {
    short sequence[7];
    short score[8];
    int expires[8];
} StatusItems;
#pragma pack()
typedef char StatusItemsSize[sizeof(StatusItems) == 62 ? 1 : -1];

extern void InitStatus(void);
extern void DestroyStatusAnim(short nAnim);
extern void MoveStatusAnims(void);
extern void DrawStatusAnims(void);
extern void MoveStatus(void);
extern void LoadStatus(void);
extern void DrawStatus(void);

#endif
