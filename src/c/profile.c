extern int open(const char *path, int oflag, ...);
extern int write(int fd, const void *buf, unsigned int n);
extern int close(int fd);
extern void _nfree(void *ptr);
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
