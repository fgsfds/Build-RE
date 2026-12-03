
extern int abs(int);
extern short AngTable[];

int GetMyAngle(int x, int y) {
    int nx = -x;
    int y11 = y << 11;

    if (nx >= 0) {
        int nx11 = nx << 11;
        if (y >= 0) {
            if (nx == y) {
                return 768;
            } else if (y > nx) {
                return (AngTable[(nx11 / y) & 2047] + 512) & 2047;
            } else {
                return ((512 - AngTable[(y11 / nx) & 2047]) + 512) & 2047;
            }
        } else {
            int ny = -y;
            if (nx == ny) {
                return 1280;
            } else if (nx <= ny) {
                return ((1024 - AngTable[(nx11 / ny) & 2047]) + 512) & 2047;
            } else {
                return (AngTable[((ny << 11) / nx) & 2047] + 1024) & 2047;
            }
        }
    } else {
        if (y >= 0) {
            int px = -nx;
            if (px == y) {
                return 256;
            } else if (px > y) {
                return (AngTable[(y11 / px) & 2047] + 2048) & 2047;
            } else {
                return ((2048 - AngTable[((px << 11) / y) & 2047]) + 512) & 2047;
            }
        } else {
            int px = -nx;
            int py = -y;
            if (px == py) {
                return 1792;
            } else if (px >= py) {
                return ((1536 - AngTable[((py << 11) / px) & 2047]) + 512) & 2047;
            } else {
                return (AngTable[((px << 11) / py) & 2047] + 1536) & 2047;
            }
        }
    }
}

short AngleDiff(short a, short b) {
    int d = (b - a) & 0x7ff;
    if (d > 0x400) {
        d = 0x800 - d;
    }
    return (short)d;
}

short AnglePick(short a, short b) {
    if ((int)AngleDiff(a, b) > 0x200) {
        b ^= 0x400;
    }
    return b;
}

short AngleDelta(short a, short b, short c) {
    short d = b - a;
    if (d < 0) {
        if ((int)d < -0x400) {
            d += 0x800;
        }
    } else {
        if ((int)d > 0x400) {
            d = -(0x800 - d);
        }
    }
    if (abs(d) > (int)c) {
        if (d < 0) {
            return -c;
        } else {
            return c;
        }
    }
    return d;
}
