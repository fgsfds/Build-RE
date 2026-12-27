#ifndef PS_HMISOS_H
#define PS_HMISOS_H

/* Watcom's 32-bit far pointers occupy six bytes. The next 32-bit field in
 * these SOS voice records starts on a four-byte boundary. */
#pragma pack(4)
typedef struct {
    unsigned wPort, wIRQ, wDMA, wParam;
} SOSHardware;

typedef struct {
    unsigned wBufferSize;
    char __far *lpBuffer;
    int wAllocateBuffer;
    unsigned wSampleRate, wParam;
    unsigned long dwParam;
    void (__far *lpFillHandler)(void);
    char __far *lpDriverMemory, __far *lpDriverMemoryCS;
    char __far *lpTimerMemory, __far *lpTimerMemoryCS;
    unsigned wTimerID, wPhysical;
} SOSInitDriver;

typedef struct {
    char __far *lpSamplePtr;
    unsigned dwSampleSize, wLoopCount, wChannel, wVolume, wSampleID;
    void (__far *lpCallback)(unsigned, unsigned, unsigned);
    unsigned wSamplePort, wSampleFlags, dwSampleByteLength;
    unsigned dwSampleLoopPoint, dwSampleLoopLength;
    unsigned dwSamplePitchAdd, wSamplePitchFraction;
    unsigned wSamplePanLocation, wSamplePanSpeed, wSamplePanDirection;
    unsigned wSamplePanStart, wSamplePanEnd;
    unsigned wSampleDelayBytes, wSampleDelayRepeat;
    unsigned dwSampleADPCMPredicted, wSampleADPCMIndex, wSampleRootNoteMIDI;
    unsigned dwSampleTemp1, dwSampleTemp2, dwSampleTemp3;
} SOSStartSample;
#pragma pack()

typedef char HardwareSize[sizeof(SOSHardware) == 16 ? 1 : -1];
typedef char DriverSize[sizeof(SOSInitDriver) == 76 ? 1 : -1];
typedef char SampleSize[sizeof(SOSStartSample) == 116 ? 1 : -1];

extern SOSHardware sNETRecordSettings;
extern SOSHardware sNETPlaySettings;
extern unsigned hNETRecordDriver;
extern unsigned hNETPlayDriver;
extern SOSInitDriver sNETRecordDriver;
extern SOSInitDriver sNETPlayDriver;
extern unsigned hNETRecordTimer;
extern unsigned hNETPlayTimer;
extern SOSStartSample sNETRecordSample;
extern SOSStartSample sNETPlaySample;
extern unsigned wNETNodes;
extern unsigned wNETSocket;
extern unsigned wNETRecordBufferSize;
extern unsigned wNETVoiceBufferSize;
extern unsigned wNETDMABufferSize;
extern unsigned wNETVoiceBuffers;
extern unsigned wNETTimerRate;
extern unsigned wNETSampleRate;
extern unsigned wNETRecordDeviceID;
extern unsigned wNETPlayDeviceID;
extern int wNETRecordEnableFlag;
extern int wNETASyncFlag;
extern int wNETInfoFlag;
extern int wNETQuietFlag;
extern int wNETAutoSettingsFlag;
extern int wNETAutoDetectFlag;
extern int wNETDebugFlag;

#endif
