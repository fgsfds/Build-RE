#include "hmisos.h"

/* Preserve the VDATA public order in a single zero-filled contribution. */
#pragma data_seg("_BSS", "BSS")
SOSHardware sNETRecordSettings = { 0 };
SOSHardware sNETPlaySettings = { 0 };
unsigned hNETRecordDriver = 0;
unsigned hNETPlayDriver = 0;
SOSInitDriver sNETRecordDriver = { 0 };
SOSInitDriver sNETPlayDriver = { 0 };
unsigned hNETRecordTimer = 0;
unsigned hNETPlayTimer = 0;
SOSStartSample sNETRecordSample = { 0 };
SOSStartSample sNETPlaySample = { 0 };
unsigned wNETNodes = 0;
unsigned wNETSocket = 0;
unsigned wNETRecordBufferSize = 0;
unsigned wNETVoiceBufferSize = 0;
unsigned wNETDMABufferSize = 0;
unsigned wNETVoiceBuffers = 0;
unsigned wNETTimerRate = 0;
unsigned wNETSampleRate = 0;
unsigned wNETRecordDeviceID = 0;
unsigned wNETPlayDeviceID = 0;
int wNETRecordEnableFlag = 0;
int wNETASyncFlag = 0;
int wNETInfoFlag = 0;
int wNETQuietFlag = 0;
int wNETAutoSettingsFlag = 0;
int wNETAutoDetectFlag = 0;
int wNETDebugFlag = 0;
#pragma data_seg()
