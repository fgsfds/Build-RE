#ifndef PS_RECORD_H
#define PS_RECORD_H

#define RECORD_SIZE 16384
enum { RECORD_CLOSED, RECORD_WRITING, RECORD_READING, RECORD_DONE };

unsigned char GetRecord(void);
void PutRecord(unsigned char val);
short OpenRecord(const char *name, short *count);
short ExecRecord(unsigned char *buf, short len);
short CloseRecord(void);

#endif
