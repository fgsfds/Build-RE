#ifndef PS_HMIINI_H
#define PS_HMIINI_H

typedef struct _tagINIInstance {
    unsigned long wFlags;
    char szName[128];
    char *pData;
    unsigned long wSize;
    unsigned long wMaxSize;
    char *pCurrent;
    unsigned long wCurrent;
    char *pSection;
    char *pItemPtr;
    char *pItem;
    char *pList;
    char *pListPtr;
} INIInstance;

typedef char INIInstanceSize[sizeof(INIInstance) == 172 ? 1 : -1];

int __cdecl hmiINIOpen(INIInstance *sInstance, char *szName);
int __cdecl hmiINIClose(INIInstance *sInstance);
int __cdecl hmiINILocateSection(INIInstance *sInstance, char *szName);
int __cdecl hmiINIGetQuery(INIInstance *sInstance, char *szItem);
int __cdecl hmiINIGetItemDecimal(INIInstance *sInstance, char *szItem, unsigned *wValue);

#endif
