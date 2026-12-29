#include "crc.h"

extern unsigned short crc16tab[];

int UpdateCRC(int crc, int val) {
    return (crc >> 8) ^ (short)crc16tab[(crc ^ val) & 0xff];
}

int CalculateCRC(unsigned char *buf, unsigned int len) {
    int crc = 0;
    unsigned int i = 0;
    if (len > 0) {
        do {
            int idx = (crc ^ *buf++) & 0xff;
            crc >>= 8;
            crc ^= crc16tab[idx];
            i++;
        } while (i < len);
    }
    return crc;
}
