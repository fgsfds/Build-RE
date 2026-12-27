extern int sprintf(char *buf, const char *fmt, ...);
extern int open(const char *path, int oflag, ...);
extern int write(int fd, const void *buf, unsigned int n);
extern int read(int fd, void *buf, unsigned int n);
extern int close(int fd);

typedef struct { char raw[37]; } sectortype;
typedef struct { char raw[32]; } walltype;
typedef struct { char raw[43]; } spritetype;

extern short numsectors, numwalls, pskybits, inita, initsect, levelnum, brightness;
extern unsigned char parallaxtype;
extern long parallaxyoffs, visibility, initx, inity, initz;
extern long lPlayerXVel, lPlayerYVel, nPlayerDAng;
extern sectortype sector[];
extern walltype wall[];
extern spritetype sprite[4096];
extern short headspritesect[1025], prevspritesect[4096], nextspritesect[4096];
extern short headspritestat[1025], prevspritestat[4096], nextspritestat[4096];
extern short startumost[1600], startdmost[1600];
extern short pskyoff[256];

int savegame(short slot) {
    char buf[80];
    int fd;
    if (slot < 0 || (int)slot >= 10) {
        return 0;
    }
    sprintf(buf, "save%1d.gam", (int)slot);
    fd = open(buf, 0x261, 0x80);
    if (fd == -1) {
        return 0;
    }
    write(fd, &numsectors, 2);
    write(fd, sector, (int)numsectors * sizeof(sectortype));
    write(fd, &numwalls, 2);
    write(fd, wall, (int)numwalls * sizeof(walltype));
    write(fd, sprite, sizeof(sprite));
    write(fd, headspritesect, sizeof(headspritesect));
    write(fd, prevspritesect, sizeof(prevspritesect));
    write(fd, nextspritesect, sizeof(nextspritesect));
    write(fd, headspritestat, sizeof(headspritestat));
    write(fd, prevspritestat, sizeof(prevspritestat));
    write(fd, nextspritestat, sizeof(nextspritestat));
    write(fd, startumost, sizeof(startumost));
    write(fd, startdmost, sizeof(startdmost));
    write(fd, &brightness, 2);
    write(fd, &visibility, 4);
    write(fd, &parallaxtype, 1);
    write(fd, &parallaxyoffs, 4);
    write(fd, pskyoff, sizeof(pskyoff));
    write(fd, &pskybits, 2);
    write(fd, &inita, 2);
    write(fd, &initsect, 2);
    write(fd, &initx, 4);
    write(fd, &inity, 4);
    write(fd, &initz, 4);
    write(fd, &levelnum, 2);
    close(fd);
    return 1;
}

int loadgame(short slot) {
    char buf[80];
    int fd;
    if (slot < 0 || (int)slot >= 10) {
        return 0;
    }
    sprintf(buf, "save%1d.gam", (int)slot);
    fd = open(buf, 0x202, 0x100);
    if (fd == -1) {
        return 0;
    }
    read(fd, &numsectors, 2);
    read(fd, sector, (int)numsectors * sizeof(sectortype));
    read(fd, &numwalls, 2);
    read(fd, wall, (int)numwalls * sizeof(walltype));
    read(fd, sprite, sizeof(sprite));
    read(fd, headspritesect, sizeof(headspritesect));
    read(fd, prevspritesect, sizeof(prevspritesect));
    read(fd, nextspritesect, sizeof(nextspritesect));
    read(fd, headspritestat, sizeof(headspritestat));
    read(fd, prevspritestat, sizeof(prevspritestat));
    read(fd, nextspritestat, sizeof(nextspritestat));
    read(fd, startumost, sizeof(startumost));
    read(fd, startdmost, sizeof(startdmost));
    read(fd, &brightness, 2);
    read(fd, &visibility, 4);
    read(fd, &parallaxtype, 1);
    read(fd, &parallaxyoffs, 4);
    read(fd, pskyoff, sizeof(pskyoff));
    read(fd, &pskybits, 2);
    read(fd, &inita, 2);
    read(fd, &initsect, 2);
    read(fd, &initx, 4);
    read(fd, &inity, 4);
    read(fd, &initz, 4);
    read(fd, &levelnum, 2);
    lPlayerXVel = 0;
    lPlayerYVel = 0;
    nPlayerDAng = 0;
    close(fd);
    return 1;
}

int savecompare(void) {
    return 1;
}
