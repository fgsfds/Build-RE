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

    if (!hmiINIOpen(&sINI, "netnow.ini")) {
        return 0;
    }
    if (!hmiINILocateSection(&sINI, "SYSTEM")) {
        hmiINIClose(&sINI);
        return 0;
    }
    wNETDebugFlag = hmiINIGetQuery(&sINI, "DebugMono");
    wNETAutoDetectFlag = hmiINIGetQuery(&sINI, "AutoDetect");
    wNETAutoSettingsFlag = hmiINIGetQuery(&sINI, "AutoSettings");
    wNETQuietFlag = hmiINIGetQuery(&sINI, "Quiet");
    wNETInfoFlag = hmiINIGetQuery(&sINI, "NETInfo");
    wNETASyncFlag = hmiINIGetQuery(&sINI, "Async");
    wNETRecordEnableFlag = hmiINIGetQuery(&sINI, "RecordEnable");

    if (!hmiINILocateSection(&sINI, "NETWORK")) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "Socket", &wNETSocket)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "Nodes", &wNETNodes)) {
        hmiINIClose(&sINI);
        return 0;
    }

    if (!hmiINILocateSection(&sINI, "VOICECHAT")) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DMABuffer", &wNETDMABufferSize)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "TimerRate", &wNETTimerRate)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "SampleRate", &wNETSampleRate)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "VBuffer", &wNETVoiceBufferSize)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "NBuffers", &wNETVoiceBuffers)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "RBuffer", &wNETRecordBufferSize)) {
        hmiINIClose(&sINI);
        return 0;
    }

    if (!hmiINILocateSection(&sINI, "PLAYDRV")) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DeviceID", &wNETPlayDeviceID)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DevicePort", &sNETPlaySettings[0])) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DeviceIRQ", &sNETPlaySettings[1])) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DeviceDMA", &sNETPlaySettings[2])) {
        hmiINIClose(&sINI);
        return 0;
    }

    if (!hmiINILocateSection(&sINI, "RECORDDRV")) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DeviceID", &wNETRecordDeviceID)) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DevicePort", &sNETRecordSettings[0])) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DeviceIRQ", &sNETRecordSettings[1])) {
        hmiINIClose(&sINI);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sINI, "DeviceDMA", &sNETRecordSettings[2])) {
        hmiINIClose(&sINI);
        return 0;
    }

    hmiINIClose(&sINI);
    return 1;
}
