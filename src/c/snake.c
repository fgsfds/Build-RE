extern void *memset(void *dst, int c, unsigned int n);

extern int nSnakeCount;
extern short SnakeFree[50];
extern int nSnakesFree;
extern short nPlayerSnake[];

void InitSnakes(void) {
    short i;
    nSnakeCount = 0;
    for (i = 0; (int)i < 50; i++) {
        SnakeFree[i] = i;
    }
    nSnakesFree = i;
    memset(nPlayerSnake, 0, 0x10);
}

short GrabSnake(void) {
    nSnakesFree--;
    return SnakeFree[nSnakesFree];
}
