extern int open(const char *path, int oflag, ...);
extern int read(int fd, void *buf, unsigned int n);
extern int write(int fd, const void *buf, unsigned int n);
extern long lseek(int fd, long offset, int origin);
extern int close(int fd);
extern void *_nmalloc(unsigned int size);
extern void _nfree(void *ptr);
extern char *strcpy(char *dst, const char *src);
extern int stricmp(const char *s1, const char *s2);
extern void *memmove(void *dst, const void *src, unsigned int n);

typedef struct {
    unsigned short wFlags;
    unsigned short pad;
    char szName[128];
    char *pData;
    unsigned long wSize;
    unsigned long wMaxSize;
    char *pCurrent;
    unsigned long wCurrent;
    char *pSection;
    char *pItem;
    char *pItemPtr;
    unsigned long wItemSize;
    char *pListPtr;
} INIInstance;

extern int __cdecl hmiINILocateSection(INIInstance *inst, char *szSection);
extern int __cdecl hmiINILocateItem(INIInstance *inst, char *szItem);
extern int __cdecl hmiINIGetDecimal(INIInstance *inst, int *pwValue);
extern int __cdecl hmiINIGetString(INIInstance *inst, char *szString, int wMaxSize);
extern int __cdecl hmiINIWriteString(INIInstance *inst, char *szString);

int __cdecl hmiINIClose(INIInstance *inst) {
    int fd;
    if (inst->wFlags & 0x8000) {
        fd = open(inst->szName, 0x262, 0);
        if (fd == -1) {
            _nfree(inst->pData);
            return 0;
        }
        write(fd, inst->pData, inst->wSize);
        close(fd);
    }
    _nfree(inst->pData);
    return 1;
}

int __cdecl hmiINIGetQuery(INIInstance *inst, char *szItem) {
    char szBuffer[32];
    if (!hmiINILocateItem(inst, szItem)) {
        return 0;
    }
    if (!hmiINIGetString(inst, szBuffer, 0x20)) {
        return 0;
    }
    if (stricmp(szBuffer, "yes") == 0) {
        return 1;
    }
    return 0;
}

int __cdecl hmiINIGetItemDecimal(INIInstance *inst, char *szItem, int *pwValue) {
    if (!hmiINILocateItem(inst, szItem)) {
        return 0;
    }
    if (!hmiINIGetDecimal(inst, pwValue)) {
        return 0;
    }
    return 1;
}

int __cdecl hmiINIGetItemString(INIInstance *inst, char *szItem, char *szString, int wMaxSize) {
    if (!hmiINILocateItem(inst, szItem)) {
        return 0;
    }
    if (!hmiINIGetString(inst, szString, wMaxSize)) {
        return 0;
    }
    return 1;
}

int __cdecl hmiINIWriteQuery(INIInstance *inst, char *szItem, int wFlag) {
    if (!hmiINILocateItem(inst, szItem)) {
        return 0;
    }
    if (wFlag) {
        if (!hmiINIWriteString(inst, "YES")) {
            return 0;
        }
    } else {
        if (!hmiINIWriteString(inst, "NO")) {
            return 0;
        }
    }
    return 1;
}

int __cdecl hmiINIDeleteItem(INIInstance *inst, char *szItem) {
    char *pData;
    int wIndex;
    wIndex = 0;
    if (!hmiINILocateItem(inst, szItem)) {
        return 0;
    }
    pData = inst->pItem;
    while (pData[wIndex] != '\n') {
        wIndex++;
    }
    wIndex++;
    memmove(pData, pData + wIndex, (inst->pData + inst->wSize) - (pData + wIndex));
    inst->wSize -= wIndex;
    inst->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIDeleteSection(INIInstance *inst, char *szSection) {
    char *pData;
    char *pEOF;
    int wIndex;
    if (!hmiINILocateSection(inst, szSection)) {
        return 0;
    }
    pData = inst->pSection;
    pEOF = inst->pData + inst->wSize;
    wIndex = 1;
    while (pData[wIndex] != '[' && pData + wIndex < pEOF) {
        wIndex++;
    }
    memmove(pData, pData + wIndex, pEOF - (pData + wIndex));
    inst->wSize -= wIndex;
    inst->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIOpen(INIInstance *inst, char *szName) {
    int fd;
    strcpy(inst->szName, szName);
    fd = open(szName, 0x200);
    if (fd == -1) {
        return 0;
    }
    inst->wSize = lseek(fd, 0, 2);
    inst->wMaxSize = inst->wSize + 0x400;
    lseek(fd, 0, 0);
    inst->pData = _nmalloc(inst->wMaxSize);
    if (!inst->pData) {
        close(fd);
        return 0;
    }
    if (read(fd, inst->pData, inst->wSize) != (int)inst->wSize) {
        close(fd);
        _nfree(inst->pData);
        return 0;
    }
    close(fd);
    inst->pCurrent = inst->pData;
    inst->wCurrent = 0;
    inst->pItemPtr = 0;
    inst->wItemSize = 0;
    inst->pItem = 0;
    inst->pListPtr = 0;
    inst->wFlags &= ~0x8000;
    return 1;
}

int __cdecl hmiINILocateSection(INIInstance *inst, char *szSection) {
    char *pData;
    char *pSection;
    char *pName;
    unsigned long wIndex;
    int wFound;

    wFound = 0;
    pData = inst->pData;
    wIndex = 0;
    do {
        if (*pData == '[') {
            pSection = pData;
            pData++;
            pName = szSection;
            while (*pData == *pName && wIndex < inst->wSize) {
                pName++;
                pData++;
                wIndex++;
            }
            if (*pData == ']' && *pName == 0) {
                wFound = 1;
                while (*pData != '\n') {
                    pData++;
                }
                pData++;
                inst->pListPtr = pData;
                inst->pCurrent = pData;
                inst->wCurrent = wIndex;
                inst->pSection = pSection;
            }
        }
        pData++;
        wIndex++;
    } while (!wFound && wIndex < inst->wSize);
    return wFound;
}

int __cdecl hmiINILocateItem(INIInstance *inst, char *szItem) {
    char *pData;
    char *pItem;
    char *pName;
    unsigned long wIndex;
    int wFound;

    wFound = 0;
    pData = inst->pCurrent;
    wIndex = inst->wCurrent;
    do {
        pName = szItem;
        if (*pData == *pName) {
            pItem = pData;
            pData++;
            pName++;
            wIndex++;
            while (*pData == *pName && wIndex < inst->wSize) {
                pData++;
                pName++;
                wIndex++;
            }
            if (*pName == 0) {
                while (*pData != '=' && *pData != '\r') {
                    pData++;
                    wIndex++;
                }
                if (*pData == '=') {
                    pData++;
                    wIndex++;
                    inst->pItemPtr = pData;
                } else {
                    inst->pItemPtr = 0;
                }
                inst->pItem = pItem;
                inst->wItemSize = 0;
                wFound = 1;
            }
        }
        pData++;
        wIndex++;
    } while (!wFound && wIndex < inst->wSize && *pData != '[');
    return wFound;
}

int __cdecl hmiINIGetRawString(INIInstance *inst, char *szString, unsigned int wMaxSize) {
    char *pData;
    char *pEOF;
    int wIndex;

    pData = inst->pListPtr;
    if (pData == 0 || *pData == '[' || *pData == '\r') {
        return 0;
    }
    pEOF = inst->pData + inst->wSize;
    wIndex = 0;
    while (*pData == ' ') {
        pData++;
    }
    while (*pData != '\r' && wIndex < wMaxSize - 1) {
        szString[wIndex++] = *pData++;
    }
    szString[wIndex] = 0;
    pData += 2;
    if (pData >= pEOF) {
        inst->pListPtr = 0;
    } else {
        inst->pListPtr = pData;
    }
    return 1;
}
