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

extern int __cdecl hmiINIOpen(INIInstance *inst, char *szName);
extern int __cdecl hmiINIClose(INIInstance *inst);
extern int __cdecl hmiINILocateSection(INIInstance *inst, char *szSection);
extern int __cdecl hmiINIGetQuery(INIInstance *inst, char *szItem);
extern int __cdecl hmiINIGetItemDecimal(INIInstance *inst, char *szItem, int *pwValue);

extern int wNETDebugFlag;
extern int wNETAutoDetectFlag;
extern int wNETAutoSettingsFlag;
extern int wNETQuietFlag;
extern int wNETInfoFlag;
extern int wNETASyncFlag;
extern int wNETRecordEnableFlag;
extern int wNETSocket;
extern int wNETNodes;
extern int wNETDMABufferSize;
extern int wNETTimerRate;
extern int wNETSampleRate;
extern int wNETVoiceBufferSize;
extern int wNETVoiceBuffers;
extern int wNETRecordBufferSize;
extern int wNETPlayDeviceID;
extern int sNETPlaySettings[3];
extern int wNETRecordDeviceID;
extern int sNETRecordSettings[3];

int hmiVCHATInit(void) {
    INIInstance sINI;

    if (!hmiINIOpen(&sINI, "HMIVCH.INI")) {
        return 0;
    }
    if (!hmiINILocateSection(&sINI, "DEBUG1")) {
        hmiINIClose(&sINI);
        return 0;
    }
    wNETDebugFlag = hmiINIGetQuery(&sINI, "DEBUGFLAG");
    wNETAutoDetectFlag = hmiINIGetQuery(&sINI, "AUTODETECT");
    wNETAutoSettingsFlag = hmiINIGetQuery(&sINI, "AUTOSETTINGS");
    wNETQuietFlag = hmiINIGetQuery(&sINI, "QUIET");
    wNETInfoFlag = hmiINIGetQuery(&sINI, "INFOMSG");
    wNETASyncFlag = hmiINIGetQuery(&sINI, "ASYNC");
    wNETRecordEnableFlag = hmiINIGetQuery(&sINI, "RECORDENABLE");

    if (!hmiINILocateSection(&sINI, "NETWORK")) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "SOCKET", &wNETSocket)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "NODES", &wNETNodes)) {
        hmiINIClose(&sINI);
        return 0;
    }

    if (!hmiINILocateSection(&sINI, "VOICECFG1")) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DMABUFSIZ", &wNETDMABufferSize)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "TIMERRATE", &wNETTimerRate)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "SAMPLERATE", &wNETSampleRate)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "VBUFSIZ", &wNETVoiceBufferSize)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "VBUFFERS", &wNETVoiceBuffers)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "RBUFSIZ", &wNETRecordBufferSize)) {
        hmiINIClose(&sINI);
        return 0;
    }

    if (!hmiINILocateSection(&sINI, "PLAYDEV")) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DEVICEID", &wNETPlayDeviceID)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "IO_ADDRESS", &sNETPlaySettings[0])) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "INTERRUPT", &sNETPlaySettings[1])) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DMACHAN01", &sNETPlaySettings[2])) {
        hmiINIClose(&sINI);
        return 0;
    }

    if (!hmiINILocateSection(&sINI, "RECORDDEV")) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DEVICEID", &wNETRecordDeviceID)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "IO_ADDRESS", &sNETRecordSettings[0])) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "INTERRUPT", &sNETRecordSettings[1])) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DMACHAN01", &sNETRecordSettings[2])) {
        hmiINIClose(&sINI);
        return 0;
    }

    hmiINIClose(&sINI);
    return 1;
}
