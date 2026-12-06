extern int open(const char *path, int oflag, ...);
extern int read(int fd, void *buf, unsigned int n);
extern int write(int fd, const void *buf, unsigned int n);
extern long lseek(int fd, long offset, int origin);
extern int close(int fd);
extern void *_nmalloc(unsigned int size);
extern void _nfree(void *ptr);
extern char *strcpy(char *dst, const char *src);
extern unsigned int strlen(const char *s);
extern int stricmp(const char *s1, const char *s2);
extern int atoi(const char *s);
extern char *_itoa(int value, char *buffer, int radix);
extern int _toupper(int c);
extern void *memmove(void *dst, const void *src, unsigned int n);

extern unsigned long szHexNumbers[];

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
extern int __cdecl hmiINIGetString(INIInstance *inst, char *szString, unsigned int wMaxSize);
extern int __cdecl hmiINIWriteDecimal(INIInstance *inst, int wValue);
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

int hmiINIGetHexIndex(unsigned char ch) {
    unsigned long wIndex;
    for (wIndex = 0; wIndex < 0x10; wIndex++) {
        if (((unsigned char *)szHexNumbers[0])[wIndex] == _toupper(ch)) {
            return wIndex;
        }
    }
    return -1;
}

unsigned long hmiINIHex2Decimal(char *szHex) {
    unsigned long wDecimal;
    unsigned long wDigits;
    unsigned long wPad;
    unsigned long wIndex;

    wDecimal = 0;
    wDigits = strlen(szHex);
    wIndex = 0;
    do {
        wDecimal += hmiINIGetHexIndex(szHex[wIndex++]) * szHexNumbers[wDigits];
        wDigits--;
    } while (wDigits > 0);
    return wDecimal;
}

int __cdecl hmiINIGetDecimal(INIInstance *inst, int *pwValue) {
    char *pData;
    int wDecimal;
    int wIndex;
    char szBuffer[32];

    if (inst->wItemSize != 0) {
        pData = (char *)inst->wItemSize;
    } else {
        pData = inst->pItemPtr;
    }
    if (pData == 0) {
        return 0;
    }
    while (*pData == ' ') {
        pData++;
    }
    if (*pData == '\r') {
        return 0;
    }
    wIndex = 0;
    while (*pData != '\r' && *pData != ',' && *pData != ' ') {
        szBuffer[wIndex++] = *pData++;
    }
    szBuffer[wIndex] = 0;
    if (wIndex == 0) {
        return 0;
    }
    while (*pData == ' ') {
        pData++;
    }
    if (*pData == ',') {
        ++pData;
        inst->wItemSize = (unsigned long)pData;
    } else {
        inst->wItemSize = (unsigned long)pData;
    }
    if (szBuffer[1] == 'x') {
        wDecimal = hmiINIHex2Decimal(&szBuffer[2]);
    } else {
        wDecimal = atoi(szBuffer);
    }
    *pwValue = wDecimal;
    return 1;
}

int __cdecl hmiINIGetString(INIInstance *inst, char *szString, unsigned int wMaxSize) {
    char *pData;
    unsigned int wIndex;

    if (inst->wItemSize != 0) {
        pData = (char *)inst->wItemSize;
    } else {
        pData = inst->pItemPtr;
    }
    if (pData == 0) {
        return 0;
    }
    wIndex = 0;
    while (*pData == ' ') {
        pData++;
    }
    while (*pData != '\r' && *pData != ',' && wIndex < wMaxSize - 1) {
        szString[wIndex++] = *pData++;
    }
    szString[wIndex] = 0;
    if (wIndex == wMaxSize - 1) {
        while (*pData != '\r' && *pData != ',') {
            pData++;
        }
    }
    if (*pData == ',') {
        ++pData;
        inst->wItemSize = (unsigned long)pData;
    } else {
        inst->wItemSize = (unsigned long)pData;
    }
    return 1;
}

int __cdecl hmiINIWriteDecimal(INIInstance *inst, int wValue) {
    char *pData;
    char *pStart;
    unsigned long wIndex;
    unsigned long wOldSize;
    unsigned long wNewSize;
    unsigned long wMoveSize;
    char szBuffer[32];

    if (inst->pItemPtr == 0) {
        return 0;
    }
    pData = inst->pItemPtr;
    while (*pData == ' ') {
        pData++;
    }
    pStart = pData;
    wOldSize = 0;
    while (*pData != '\r') {
        szBuffer[wOldSize++] = *pData++;
    }
    szBuffer[wOldSize] = 0;
    if (szBuffer[1] == 'x') {
        _itoa(wValue, &szBuffer[2], 16);
    } else {
        _itoa(wValue, szBuffer, 10);
    }
    wNewSize = strlen(szBuffer);
    if (wNewSize < wOldSize) {
        wMoveSize = (inst->pData + inst->wSize - pStart) - (wOldSize - wNewSize);
        memmove(pStart, pStart + (wOldSize - wNewSize), wMoveSize);
        inst->wSize -= (wOldSize - wNewSize);
    } else if (wNewSize > wOldSize) {
        if (inst->wSize + (wNewSize - wOldSize) > inst->wMaxSize) {
            return 0;
        }
        wMoveSize = (inst->pData + inst->wSize - pStart) + (wNewSize - wOldSize);
        memmove(pStart + (wNewSize - wOldSize), pStart, wMoveSize);
        inst->wSize += (wNewSize - wOldSize);
    }
    wIndex = 0;
    while (szBuffer[wIndex] != 0) {
        *pStart++ = szBuffer[wIndex++];
    }
    inst->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIWriteString(INIInstance *inst, char *szString) {
    char *pData;
    char *pStart;
    unsigned long wMoveSize;
    unsigned long wNewSize;
    unsigned long wOldSize;

    pData = inst->pItemPtr;
    if (pData == 0) {
        return 0;
    }
    wOldSize = 0;
    while (*pData == ' ') {
        pData++;
    }
    pStart = pData;
    while (*pData++ != '\r') {
        wOldSize++;
    }
    wNewSize = strlen(szString);
    if (wNewSize < wOldSize) {
        wMoveSize = (inst->pData + inst->wSize - pStart) - (wOldSize - wNewSize);
        memmove(pStart, pStart + (wOldSize - wNewSize), wMoveSize);
        inst->wSize -= (wOldSize - wNewSize);
    } else if (wNewSize > wOldSize) {
        if (inst->wSize + (wNewSize - wOldSize) > inst->wMaxSize) {
            return 0;
        }
        wMoveSize = (inst->pData + inst->wSize - pStart) + (wNewSize - wOldSize);
        memmove(pStart + (wNewSize - wOldSize), pStart, wMoveSize);
        inst->wSize += (wNewSize - wOldSize);
    }
    while (*szString != 0) {
        *pStart++ = *szString++;
    }
    inst->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIAddSection(INIInstance *inst, char *szSection) {
    char *pData;
    unsigned long wSize;

    if (hmiINILocateSection(inst, szSection)) {
        return 0;
    }
    pData = inst->pData + inst->wSize;
    wSize = strlen(szSection) + 6;
    if (inst->wSize + wSize > inst->wMaxSize) {
        return 0;
    }
    *pData++ = '\r';
    *pData++ = '\n';
    inst->pSection = pData;
    *pData++ = '[';
    while (*szSection != 0) {
        *pData++ = *szSection++;
    }
    *pData++ = ']';
    *pData++ = '\r';
    *pData++ = '\n';
    inst->pListPtr = pData;
    inst->pCurrent = pData;
    inst->wSize += wSize;
    inst->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIAddItemString(INIInstance *inst, char *szItem, char *szString, int wJustify) {
    char *pData;
    unsigned long wSize;

    if (hmiINILocateItem(inst, szItem)) {
        hmiINIWriteString(inst, szString);
        return 1;
    }
    pData = inst->pCurrent;
    wSize = strlen(szString) + (wJustify + 4);
    if (inst->wSize + wSize > inst->wMaxSize) {
        return 0;
    }
    memmove(pData + wSize, pData, inst->pData + inst->wSize - pData);
    while (*szItem != 0) {
        *pData++ = *szItem++;
        wJustify--;
    }
    while (wJustify-- != 0) {
        *pData++ = ' ';
    }
    *pData++ = '=';
    *pData++ = ' ';
    while (*szString != 0) {
        *pData++ = *szString++;
    }
    *pData++ = '\r';
    *pData++ = '\n';
    inst->wSize += wSize;
    inst->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIAddItemDecimal(INIInstance *inst, char *szItem, int wValue, int wJustify, int wRadix) {
    char *pData;
    unsigned long wSize;
    unsigned long wIndex;
    char szBuffer[32];

    if (hmiINILocateItem(inst, szItem)) {
        hmiINIWriteDecimal(inst, wValue);
        return 1;
    }
    if (wRadix == 16) {
        szBuffer[0] = '0';
        szBuffer[1] = 'x';
        _itoa(wValue, &szBuffer[2], 16);
    } else {
        _itoa(wValue, szBuffer, 10);
    }
    pData = inst->pCurrent;
    wSize = strlen(szBuffer) + (wJustify + 4);
    if (inst->wSize + wSize > inst->wMaxSize) {
        return 0;
    }
    memmove(pData + wSize, pData, inst->pData + inst->wSize - pData);
    while (*szItem != 0) {
        *pData++ = *szItem++;
        wJustify--;
    }
    while (wJustify-- != 0) {
        *pData++ = ' ';
    }
    *pData++ = '=';
    *pData++ = ' ';
    wIndex = 0;
    while (szBuffer[wIndex] != 0) {
        *pData++ = szBuffer[wIndex++];
    }
    *pData++ = '\r';
    *pData++ = '\n';
    inst->wSize += wSize;
    inst->wFlags |= 0x8000;
    return 1;
}
