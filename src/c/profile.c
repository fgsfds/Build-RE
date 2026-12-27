#include "hmiini.h"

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

/* wPlaces counts the remaining digits, starting at one for units. */
static char *szHexNumbers = "0123456789ABCDEF";
static unsigned long wMultiplier[8] = {
    0x1, 0x10, 0x100, 0x1000, 0x10000, 0x100000, 0x1000000, 0x10000000
};

int hmiINIGetHexIndex(unsigned char bValue);
unsigned long hmiINIHex2Decimal(char *szHexValue);

int __cdecl hmiINIOpen(INIInstance *sInstance, char *szName) {
    int hFile;
    strcpy(sInstance->szName, szName);
    hFile = open(szName, 0x200);
    if (hFile == -1) {
        return 0;
    }
    sInstance->wSize = lseek(hFile, 0, 2);
    sInstance->wMaxSize = sInstance->wSize + 0x400;
    lseek(hFile, 0, 0);
    if (!(sInstance->pData = _nmalloc(sInstance->wMaxSize))) {
        close(hFile);
        return 0;
    }
    if (read(hFile, sInstance->pData, sInstance->wSize) != (int)sInstance->wSize) {
        close(hFile);
        _nfree(sInstance->pData);
        return 0;
    }
    close(hFile);
    sInstance->pCurrent = sInstance->pData;
    sInstance->wCurrent = 0;
    sInstance->pItem = 0;
    sInstance->pList = 0;
    sInstance->pItemPtr = 0;
    sInstance->pListPtr = 0;
    sInstance->wFlags &= ~0x8000;
    return 1;
}

int __cdecl hmiINIClose(INIInstance *sInstance) {
    int hFile;
    if (sInstance->wFlags & 0x8000) {
        hFile = open(sInstance->szName, 0x262, 0);
        if (hFile == -1) {
            _nfree(sInstance->pData);
            return 0;
        }
        write(hFile, sInstance->pData, sInstance->wSize);
        close(hFile);
    }
    _nfree(sInstance->pData);
    return 1;
}

int __cdecl hmiINILocateSection(INIInstance *sInstance, char *szName) {
    char *pDataPtr;
    char *pSectionPtr;
    char *szSection;
    unsigned long wIndex;
    int wFoundFlag;

    wFoundFlag = 0;
    pDataPtr = sInstance->pData;
    wIndex = 0;
    do {
        if (*pDataPtr == '[') {
            pSectionPtr = pDataPtr;
            pDataPtr++;
            szSection = szName;
            while (*pDataPtr == *szSection && wIndex < sInstance->wSize) {
                szSection++;
                pDataPtr++;
                wIndex++;
            }
            if (*pDataPtr == ']' && *szSection == 0) {
                wFoundFlag = 1;
                while (*pDataPtr != '\n') {
                    pDataPtr++;
                }
                pDataPtr++;
                sInstance->pListPtr = pDataPtr;
                sInstance->pCurrent = pDataPtr;
                sInstance->wCurrent = wIndex;
                sInstance->pSection = pSectionPtr;
            }
        }
        pDataPtr++;
        wIndex++;
    } while (!wFoundFlag && wIndex < sInstance->wSize);
    return wFoundFlag;
}

int __cdecl hmiINILocateItem(INIInstance *sInstance, char *szItem) {
    char *pDataPtr;
    char *pItemPtr;
    char *szSearch;
    unsigned long wIndex;
    int wFoundFlag;

    wFoundFlag = 0;
    pDataPtr = sInstance->pCurrent;
    wIndex = sInstance->wCurrent;
    do {
        szSearch = szItem;
        if (*pDataPtr == *szSearch) {
            pItemPtr = pDataPtr;
            pDataPtr++;
            szSearch++;
            wIndex++;
            while (*pDataPtr == *szSearch && wIndex < sInstance->wSize) {
                pDataPtr++;
                szSearch++;
                wIndex++;
            }
            if (*szSearch == 0) {
                while (*pDataPtr != '=' && *pDataPtr != '\r') {
                    pDataPtr++;
                    wIndex++;
                }
                if (*pDataPtr == '=') {
                    pDataPtr++;
                    wIndex++;
                    sInstance->pItem = pDataPtr;
                } else {
                    sInstance->pItem = 0;
                }
                sInstance->pItemPtr = pItemPtr;
                sInstance->pList = 0;
                wFoundFlag = 1;
            }
        }
        pDataPtr++;
        wIndex++;
    } while (!wFoundFlag && wIndex < sInstance->wSize && *pDataPtr != '[');
    return wFoundFlag;
}

int __cdecl hmiINIGetDecimal(INIInstance *sInstance, unsigned *wValue) {
    char *pDataPtr;
    int wDValue;
    int wIndex;
    char bBuffer[32];

    if (sInstance->pList != 0) {
        pDataPtr = sInstance->pList;
    } else {
        pDataPtr = sInstance->pItem;
    }
    if (pDataPtr == 0) {
        return 0;
    }
    while (*pDataPtr == ' ') {
        pDataPtr++;
    }
    if (*pDataPtr == '\r') {
        return 0;
    }
    wIndex = 0;
    while (*pDataPtr != '\r' && *pDataPtr != ',' && *pDataPtr != ' ') {
        bBuffer[wIndex++] = *pDataPtr++;
    }
    bBuffer[wIndex] = 0;
    if (wIndex == 0) {
        return 0;
    }
    while (*pDataPtr == ' ') {
        pDataPtr++;
    }
    if (*pDataPtr == ',') {
        ++pDataPtr;
        sInstance->pList = pDataPtr;
    } else {
        sInstance->pList = pDataPtr;
    }
    if (bBuffer[1] == 'x') {
        wDValue = hmiINIHex2Decimal(&bBuffer[2]);
    } else {
        wDValue = atoi(bBuffer);
    }
    *wValue = wDValue;
    return 1;
}

int __cdecl hmiINIGetString(INIInstance *sInstance, char *pString, unsigned int wMaxLength) {
    char *pDataPtr;
    unsigned int wIndex;

    if (sInstance->pList != 0) {
        pDataPtr = sInstance->pList;
    } else {
        pDataPtr = sInstance->pItem;
    }
    if (pDataPtr == 0) {
        return 0;
    }
    wIndex = 0;
    while (*pDataPtr == ' ') {
        pDataPtr++;
    }
    while (*pDataPtr != '\r' && *pDataPtr != ',' && wIndex < wMaxLength - 1) {
        pString[wIndex++] = *pDataPtr++;
    }
    pString[wIndex] = 0;
    if (wIndex == wMaxLength - 1) {
        while (*pDataPtr != '\r' && *pDataPtr != ',') {
            pDataPtr++;
        }
    }
    if (*pDataPtr == ',') {
        ++pDataPtr;
        sInstance->pList = pDataPtr;
    } else {
        sInstance->pList = pDataPtr;
    }
    return 1;
}

int __cdecl hmiINIGetRawString(INIInstance *sInstance, char *pString, unsigned int wMaxLength) {
    char *pDataPtr;
    char *pEOFPtr;
    int wIndex;

    pDataPtr = sInstance->pListPtr;
    if (pDataPtr == 0 || *pDataPtr == '[' || *pDataPtr == '\r') {
        return 0;
    }
    pEOFPtr = sInstance->pData + sInstance->wSize;
    wIndex = 0;
    while (*pDataPtr == ' ') {
        pDataPtr++;
    }
    while (*pDataPtr != '\r' && wIndex < wMaxLength - 1) {
        pString[wIndex++] = *pDataPtr++;
    }
    pString[wIndex] = 0;
    pDataPtr += 2;
    if (pDataPtr >= pEOFPtr) {
        sInstance->pListPtr = 0;
    } else {
        sInstance->pListPtr = pDataPtr;
    }
    return 1;
}

int __cdecl hmiINIWriteDecimal(INIInstance *sInstance, int wValue) {
    char *pDataPtr;
    char *pValuePtr;
    unsigned long wIndex;
    unsigned long wStringSize;
    unsigned long wDecimalSize;
    unsigned long wMoveSize;
    char bBuffer[32];

    if (sInstance->pItem == 0) {
        return 0;
    }
    pDataPtr = sInstance->pItem;
    while (*pDataPtr == ' ') {
        pDataPtr++;
    }
    pValuePtr = pDataPtr;
    wStringSize = 0;
    while (*pDataPtr != '\r') {
        bBuffer[wStringSize++] = *pDataPtr++;
    }
    bBuffer[wStringSize] = 0;
    if (bBuffer[1] == 'x') {
        _itoa(wValue, &bBuffer[2], 16);
    } else {
        _itoa(wValue, bBuffer, 10);
    }
    wDecimalSize = strlen(bBuffer);
    if (wDecimalSize < wStringSize) {
        wMoveSize = (sInstance->pData + sInstance->wSize - pValuePtr) - (wStringSize - wDecimalSize);
        memmove(pValuePtr, pValuePtr + (wStringSize - wDecimalSize), wMoveSize);
        sInstance->wSize -= (wStringSize - wDecimalSize);
    } else if (wDecimalSize > wStringSize) {
        if (sInstance->wSize + (wDecimalSize - wStringSize) > sInstance->wMaxSize) {
            return 0;
        }
        wMoveSize = (sInstance->pData + sInstance->wSize - pValuePtr) + (wDecimalSize - wStringSize);
        memmove(pValuePtr + (wDecimalSize - wStringSize), pValuePtr, wMoveSize);
        sInstance->wSize += (wDecimalSize - wStringSize);
    }
    wIndex = 0;
    while (bBuffer[wIndex] != 0) {
        *pValuePtr++ = bBuffer[wIndex++];
    }
    sInstance->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIWriteString(INIInstance *sInstance, char *szString) {
    char *pDataPtr;
    char *pStringPtr;
    unsigned long wMoveSize;
    unsigned long wSourceSize;
    unsigned long wDestSize;

    pDataPtr = sInstance->pItem;
    if (pDataPtr == 0) {
        return 0;
    }
    wDestSize = 0;
    while (*pDataPtr == ' ') {
        pDataPtr++;
    }
    pStringPtr = pDataPtr;
    while (*pDataPtr++ != '\r') {
        wDestSize++;
    }
    wSourceSize = strlen(szString);
    if (wSourceSize < wDestSize) {
        wMoveSize = (sInstance->pData + sInstance->wSize - pStringPtr) - (wDestSize - wSourceSize);
        memmove(pStringPtr, pStringPtr + (wDestSize - wSourceSize), wMoveSize);
        sInstance->wSize -= (wDestSize - wSourceSize);
    } else if (wSourceSize > wDestSize) {
        if (sInstance->wSize + (wSourceSize - wDestSize) > sInstance->wMaxSize) {
            return 0;
        }
        wMoveSize = (sInstance->pData + sInstance->wSize - pStringPtr) + (wSourceSize - wDestSize);
        memmove(pStringPtr + (wSourceSize - wDestSize), pStringPtr, wMoveSize);
        sInstance->wSize += (wSourceSize - wDestSize);
    }
    while (*szString != 0) {
        *pStringPtr++ = *szString++;
    }
    sInstance->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIGetQuery(INIInstance *sInstance, char *szItem) {
    char bBuffer[32];
    if (!hmiINILocateItem(sInstance, szItem)) {
        return 0;
    }
    if (!hmiINIGetString(sInstance, bBuffer, 0x20)) {
        return 0;
    }
    if (stricmp(bBuffer, "YES") == 0) {
        return 1;
    }
    return 0;
}

int __cdecl hmiINIGetItemDecimal(INIInstance *sInstance, char *szItem, unsigned *wValue) {
    if (!hmiINILocateItem(sInstance, szItem)) {
        return 0;
    }
    if (!hmiINIGetDecimal(sInstance, wValue)) {
        return 0;
    }
    return 1;
}

int __cdecl hmiINIGetItemString(INIInstance *sInstance, char *szItem, char *pString, int wMaxSize) {
    if (!hmiINILocateItem(sInstance, szItem)) {
        return 0;
    }
    if (!hmiINIGetString(sInstance, pString, wMaxSize)) {
        return 0;
    }
    return 1;
}

int __cdecl hmiINIWriteQuery(INIInstance *sInstance, char *szItem, int wState) {
    if (!hmiINILocateItem(sInstance, szItem)) {
        return 0;
    }
    if (wState) {
        if (!hmiINIWriteString(sInstance, "Yes")) {
            return 0;
        }
    } else {
        if (!hmiINIWriteString(sInstance, "No")) {
            return 0;
        }
    }
    return 1;
}

int __cdecl hmiINIDeleteItem(INIInstance *sInstance, char *szItem) {
    char *pDataPtr;
    int wStrSize;
    wStrSize = 0;
    if (!hmiINILocateItem(sInstance, szItem)) {
        return 0;
    }
    pDataPtr = sInstance->pItemPtr;
    while (pDataPtr[wStrSize] != '\n') {
        wStrSize++;
    }
    wStrSize++;
    memmove(pDataPtr, pDataPtr + wStrSize, (sInstance->pData + sInstance->wSize) - (pDataPtr + wStrSize));
    sInstance->wSize -= wStrSize;
    sInstance->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIDeleteSection(INIInstance *sInstance, char *szSection) {
    char *pDataPtr;
    char *pEOFPtr;
    int wSize;
    if (!hmiINILocateSection(sInstance, szSection)) {
        return 0;
    }
    pDataPtr = sInstance->pSection;
    pEOFPtr = sInstance->pData + sInstance->wSize;
    wSize = 1;
    while (pDataPtr[wSize] != '[' && pDataPtr + wSize < pEOFPtr) {
        wSize++;
    }
    memmove(pDataPtr, pDataPtr + wSize, pEOFPtr - (pDataPtr + wSize));
    sInstance->wSize -= wSize;
    sInstance->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIAddSection(INIInstance *sInstance, char *szSection) {
    char *pDataPtr;
    unsigned long wSize;

    if (hmiINILocateSection(sInstance, szSection)) {
        return 0;
    }
    pDataPtr = sInstance->pData + sInstance->wSize;
    wSize = strlen(szSection) + 6;
    if (sInstance->wSize + wSize > sInstance->wMaxSize) {
        return 0;
    }
    *pDataPtr++ = '\r';
    *pDataPtr++ = '\n';
    sInstance->pSection = pDataPtr;
    *pDataPtr++ = '[';
    while (*szSection != 0) {
        *pDataPtr++ = *szSection++;
    }
    *pDataPtr++ = ']';
    *pDataPtr++ = '\r';
    *pDataPtr++ = '\n';
    sInstance->pListPtr = pDataPtr;
    sInstance->pCurrent = pDataPtr;
    sInstance->wSize += wSize;
    sInstance->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIAddItemString(INIInstance *sInstance, char *szItem, char *szString, unsigned long wJustify) {
    char *pDataPtr;
    unsigned long wSize;

    if (hmiINILocateItem(sInstance, szItem)) {
        hmiINIWriteString(sInstance, szString);
        return 1;
    }
    pDataPtr = sInstance->pCurrent;
    wSize = wJustify + 4 + strlen(szString);
    if (sInstance->wSize + wSize > sInstance->wMaxSize) {
        return 0;
    }
    memmove(pDataPtr + wSize, pDataPtr, sInstance->pData + sInstance->wSize - pDataPtr);
    while (*szItem != 0) {
        *pDataPtr++ = *szItem++;
        wJustify--;
    }
    while ((int)wJustify-- != 0) {
        *pDataPtr++ = ' ';
    }
    *pDataPtr++ = '=';
    *pDataPtr++ = ' ';
    while (*szString != 0) {
        *pDataPtr++ = *szString++;
    }
    *pDataPtr++ = '\r';
    *pDataPtr++ = '\n';
    sInstance->wSize += wSize;
    sInstance->wFlags |= 0x8000;
    return 1;
}

int __cdecl hmiINIAddItemDecimal(INIInstance *sInstance, char *szItem,
        int wValue, unsigned long wJustify, int wRadix) {
    char *pDataPtr;
    unsigned long wSize;
    unsigned long wIndex;
    char szBuffer[32];

    if (hmiINILocateItem(sInstance, szItem)) {
        hmiINIWriteDecimal(sInstance, wValue);
        return 1;
    }
    if (wRadix == 16) {
        szBuffer[0] = '0';
        szBuffer[1] = 'x';
        _itoa(wValue, &szBuffer[2], 16);
    } else {
        _itoa(wValue, szBuffer, 10);
    }
    pDataPtr = sInstance->pCurrent;
    wSize = wJustify + 4 + strlen(szBuffer);
    if (sInstance->wSize + wSize > sInstance->wMaxSize) {
        return 0;
    }
    memmove(pDataPtr + wSize, pDataPtr, sInstance->pData + sInstance->wSize - pDataPtr);
    while (*szItem != 0) {
        *pDataPtr++ = *szItem++;
        wJustify--;
    }
    while ((int)wJustify-- != 0) {
        *pDataPtr++ = ' ';
    }
    *pDataPtr++ = '=';
    *pDataPtr++ = ' ';
    wIndex = 0;
    while (szBuffer[wIndex] != 0) {
        *pDataPtr++ = szBuffer[wIndex++];
    }
    *pDataPtr++ = '\r';
    *pDataPtr++ = '\n';
    sInstance->wSize += wSize;
    sInstance->wFlags |= 0x8000;
    return 1;
}

unsigned long hmiINIHex2Decimal(char *szHexValue) {
    unsigned long wDecimal;
    unsigned long wPlaces;
    unsigned long wMultIndex;
    unsigned long wIndex;

    wDecimal = 0;
    wPlaces = strlen(szHexValue);
    wIndex = 0;
    do {
        wDecimal += hmiINIGetHexIndex(szHexValue[wIndex++]) * wMultiplier[wPlaces - 1];
        wPlaces--;
    } while (wPlaces > 0);
    return wDecimal;
}

int hmiINIGetHexIndex(unsigned char bValue) {
    unsigned long wIndex;
    for (wIndex = 0; wIndex < 0x10; wIndex++) {
        if (szHexNumbers[wIndex] == _toupper(bValue)) {
            return wIndex;
        }
    }
    return -1;
}
