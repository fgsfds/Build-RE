#include "hmiini.h"
#include "hmisos.h"

int hmiVCHATInit(void) {
    INIInstance sInstance;

    if (!hmiINIOpen(&sInstance, "netnow.ini")) {
        return 0;
    }
    if (!hmiINILocateSection(&sInstance, "SYSTEM")) {
        hmiINIClose(&sInstance);
        return 0;
    }
    wNETDebugFlag = hmiINIGetQuery(&sInstance, "DebugMono");
    wNETAutoDetectFlag = hmiINIGetQuery(&sInstance, "AutoDetect");
    wNETAutoSettingsFlag = hmiINIGetQuery(&sInstance, "AutoSettings");
    wNETQuietFlag = hmiINIGetQuery(&sInstance, "Quiet");
    wNETInfoFlag = hmiINIGetQuery(&sInstance, "NETInfo");
    wNETASyncFlag = hmiINIGetQuery(&sInstance, "Async");
    wNETRecordEnableFlag = hmiINIGetQuery(&sInstance, "RecordEnable");

    if (!hmiINILocateSection(&sInstance, "NETWORK")) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "Socket", &wNETSocket)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "Nodes", &wNETNodes)) {
        hmiINIClose(&sInstance);
        return 0;
    }

    if (!hmiINILocateSection(&sInstance, "VOICECHAT")) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "DMABuffer", &wNETDMABufferSize)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "TimerRate", &wNETTimerRate)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "SampleRate", &wNETSampleRate)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "VBuffer", &wNETVoiceBufferSize)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "NBuffers", &wNETVoiceBuffers)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "RBuffer", &wNETRecordBufferSize)) {
        hmiINIClose(&sInstance);
        return 0;
    }

    if (!hmiINILocateSection(&sInstance, "PLAYDRV")) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "DeviceID", &wNETPlayDeviceID)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "DevicePort", &sNETPlaySettings.wPort)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "DeviceIRQ", &sNETPlaySettings.wIRQ)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "DeviceDMA", &sNETPlaySettings.wDMA)) {
        hmiINIClose(&sInstance);
        return 0;
    }

    if (!hmiINILocateSection(&sInstance, "RECORDDRV")) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "DeviceID", &wNETRecordDeviceID)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "DevicePort", &sNETRecordSettings.wPort)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "DeviceIRQ", &sNETRecordSettings.wIRQ)) {
        hmiINIClose(&sInstance);
        return 0;
    }
    if (!hmiINIGetItemDecimal(&sInstance, "DeviceDMA", &sNETRecordSettings.wDMA)) {
        hmiINIClose(&sInstance);
        return 0;
    }

    hmiINIClose(&sInstance);
    return 1;
}
