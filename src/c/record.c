#include <stdio.h>

#include "save.h"
#include "record.h"

/* The six-byte file header starts with the little-endian tag "OBOL". */
#define RECORD_MAGIC 0x4c4f424fUL

short record_mode = 0;
int record_limit = -1;
int record_index = RECORD_SIZE;

unsigned char record_buffer[RECORD_SIZE];
FILE *record_file;

#pragma pack(1)
typedef struct {
    unsigned long sig;
    short count;
} RecordHead;
#pragma pack()
typedef char RecordHeadSize[sizeof(RecordHead) == 6 ? 1 : -1];
RecordHead record_head;

unsigned char GetRecord(void) {
    if (record_index >= RECORD_SIZE) {
        int n;
        record_index = 0;
        n = fread(record_buffer, 1, RECORD_SIZE, record_file);
        if (n >= RECORD_SIZE) {
            record_limit = -1;
        } else {
            record_limit = n;
        }
    }
    /* Keep the original end-of-buffer test, including a zero-byte refill. */
    if (record_limit > 0 && record_limit <= record_index) {
        record_mode = RECORD_DONE;
    }
    return record_buffer[record_index++];
}

void PutRecord(unsigned char val) {
    if (record_index >= RECORD_SIZE) {
        record_index = 0;
        fwrite(record_buffer, RECORD_SIZE, 1, record_file);
    }
    record_buffer[record_index++] = val;
}

short OpenRecord(const char *name, short *count) {
    record_file = fopen(name, "rb");
    if (!record_file) {
        record_file = fopen(name, "wb");
        if (!record_file) {
            return 0;
        }
        record_head.sig = RECORD_MAGIC;
        record_head.count = *count;
        if (!fwrite(&record_head, sizeof(record_head), 1, record_file)) {
            return 0;
        }
        record_index = 0;
        record_limit = -1;
        record_mode = RECORD_WRITING;
    } else {
        if (!fread(&record_head, sizeof(record_head), 1, record_file)) {
            return 0;
        }
        if (record_head.sig != RECORD_MAGIC) {
            return 0;
        }
        *count = record_head.count;
        record_index = RECORD_SIZE;
        record_limit = -1;
        record_mode = RECORD_READING;
    }
    return 1;
}

short ExecRecord(unsigned char *buf, short len) {
    short i;
    if ((int)record_mode == RECORD_READING) {
        for (i = 0; i < len; i++) {
            buf[i] = GetRecord();
        }
        return (int)record_mode != RECORD_DONE;
    }
    if ((int)record_mode == RECORD_WRITING) {
        for (i = 0; i < len; i++) {
            PutRecord(buf[i]);
        }
        return 1;
    }
    return (int)record_mode != RECORD_DONE;
}

short CloseRecord(void) {
    switch (record_mode) {
    case RECORD_READING:
    case RECORD_DONE:
        savegame(1);
        break;
    case RECORD_WRITING:
        savegame(0);
        if (record_index && !fwrite(record_buffer, record_index, 1, record_file)) {
            return 0;
        }
        break;
    }
    fclose(record_file);
    return 1;
}
