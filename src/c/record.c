
typedef struct FILE FILE;
extern FILE *fopen(const char *path, const char *mode);
extern int fclose(FILE *fp);
extern unsigned int fread(void *ptr, unsigned int size, unsigned int n, FILE *fp);
extern unsigned int fwrite(const void *ptr, unsigned int size, unsigned int n, FILE *fp);
extern void savegame(int flag);

extern int record_index;
extern int record_limit;
extern short record_mode;
extern FILE *record_file;
extern unsigned char record_buffer[0x4000];
#pragma pack(1)
extern struct {
    unsigned long sig;
    unsigned short count;
} record_head;
#pragma pack()

unsigned char GetRecord(void) {
    if (record_index >= 0x4000) {
        int n;
        record_index = 0;
        n = fread(record_buffer, 1, 0x4000, record_file);
        if (n >= 0x4000) {
            record_limit = -1;
        } else {
            record_limit = n;
        }
    }
    if (record_limit > 0 && record_limit <= record_index) {
        record_mode = 3;
    }
    return record_buffer[record_index++];
}

void PutRecord(unsigned char val) {
    if (record_index >= 0x4000) {
        record_index = 0;
        fwrite(record_buffer, 0x4000, 1, record_file);
    }
    record_buffer[record_index++] = val;
}

int OpenRecord(const char *name, short *count) {
    record_file = fopen(name, "rb");
    if (!record_file) {
        record_file = fopen(name, "wb");
        if (!record_file) {
            return 0;
        }
        record_head.sig = 0x4c4f424fUL;
        record_head.count = *count;
        if (!fwrite(&record_head, 6, 1, record_file)) {
            return 0;
        }
        record_index = 0;
        record_limit = -1;
        record_mode = 1;
        return 1;
    }
    if (!fread(&record_head, 6, 1, record_file)) {
        return 0;
    }
    if (record_head.sig != 0x4c4f424fUL) {
        return 0;
    }
    *count = record_head.count;
    record_index = 0x4000;
    record_limit = -1;
    record_mode = 2;
    return 1;
}

int ExecRecord(unsigned char *buf, short len) {
    short i;
    if ((int)record_mode == 2) {
        for (i = 0; i < len; i++) {
            buf[i] = GetRecord();
        }
    } else if ((int)record_mode == 1) {
        for (i = 0; i < len; i++) {
            PutRecord(buf[i]);
        }
        return 1;
    }
    return record_mode != 3;
}

int CloseRecord(void) {
    switch (record_mode) {
    case 1:
        savegame(0);
        if (record_index != 0) {
            if (!fwrite(record_buffer, record_index, 1, record_file)) {
                return 0;
            }
        }
        break;
    case 2:
    case 3:
        savegame(1);
        break;
    }
    fclose(record_file);
    return 1;
}
