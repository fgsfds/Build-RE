#ifndef MACT_CRC_H
#define MACT_CRC_H

int UpdateCRC(int crc, int val);
int CalculateCRC(unsigned char *buf, unsigned int len);

#endif
