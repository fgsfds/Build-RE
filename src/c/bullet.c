extern void *memset(void *dst, int c, unsigned int n);

extern int nBulletCount;
extern short BulletFree[500];
extern int nBulletsFree;
extern short nBulletEnemy[500];
extern short sintable[];

void InitBullets(void) {
    short i;
    nBulletCount = 0;
    for (i = 0; (int)i < 500; i++) {
        BulletFree[i] = i;
    }
    nBulletsFree = i;
    memset(nBulletEnemy, 0xff, 0x3e8);
}

short GrabBullet(void) {
    nBulletsFree--;
    return BulletFree[nBulletsFree];
}

void BackUpBullet(long *x, long *y, short ang) {
    *x -= sintable[(ang + 512) & 2047] >> 11;
    *y -= sintable[ang & 2047] >> 11;
}

void SetBulletEnemy(short nBullet, short nEnemy) {
    if (nBullet >= 0) {
        nBulletEnemy[nBullet] = nEnemy;
    }
}
