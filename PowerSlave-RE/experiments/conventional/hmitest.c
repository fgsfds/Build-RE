/* Only exercise the INI reader and writer. No network or audio calls. */
#include <stdio.h>
#include "hmiini.h"
#include "hmisos.h"

int hmiVCHATInit(void);
int __cdecl hmiINIAddItemString(INIInstance *, char *, char *, unsigned long);
int __cdecl hmiINIAddItemDecimal(INIInstance *, char *, int, unsigned long, int);
int __cdecl hmiINIAddSection(INIInstance *, char *);

int main(void)
{
    FILE *ini;
    INIInstance profile;

    if (hmiVCHATInit()) return 1;
    ini = fopen("netnow.ini", "wb");
    if (!ini) return 2;
    fputs("[SYSTEM]\r\nDebugMono = Yes\r\nAutoDetect = NO\r\nAutoSettings = yes\r\n"
          "Quiet = YES\r\nNETInfo = No\r\nAsync = YES\r\nRecordEnable = No\r\n"
          "[NETWORK]\r\nSocket = 0x45Ab\r\nNodes = 7\r\n"
          "[VOICECHAT]\r\nDMABuffer = 4096\r\nTimerRate = 120\r\nSampleRate = 11025\r\n"
          "VBuffer = 512\r\nNBuffers = 3\r\nRBuffer = 2048\r\n"
          "[PLAYDRV]\r\nDeviceID = 5\r\nDevicePort = 0x220\r\nDeviceIRQ = 7\r\nDeviceDMA = 1\r\n"
          "[RECORDDRV]\r\nDeviceID = 9\r\nDevicePort = 0x240\r\nDeviceIRQ = 5\r\nDeviceDMA = 3\r\n",
          ini);
    if (fclose(ini)) return 3;
    if (!hmiVCHATInit()) return 4;
    if (!wNETDebugFlag || wNETAutoDetectFlag || !wNETAutoSettingsFlag || !wNETQuietFlag ||
        wNETInfoFlag || !wNETASyncFlag || wNETRecordEnableFlag) return 5;
    if (wNETSocket != 0x45ab || wNETNodes != 7 || wNETDMABufferSize != 4096 ||
        wNETTimerRate != 120 || wNETSampleRate != 11025 || wNETVoiceBufferSize != 512 ||
        wNETVoiceBuffers != 3 || wNETRecordBufferSize != 2048) return 6;
    if (wNETPlayDeviceID != 5 || sNETPlaySettings.wPort != 0x220 ||
        sNETPlaySettings.wIRQ != 7 || sNETPlaySettings.wDMA != 1 || sNETPlaySettings.wParam) return 7;
    if (wNETRecordDeviceID != 9 || sNETRecordSettings.wPort != 0x240 ||
        sNETRecordSettings.wIRQ != 5 || sNETRecordSettings.wDMA != 3 || sNETRecordSettings.wParam) return 8;

    if (!hmiINIOpen(&profile, "netnow.ini")) return 9;
    if (!hmiINIAddSection(&profile, "TEST")) return 10;
    if (!hmiINIAddItemString(&profile, "Name", "synthetic", 8)) return 11;
    if (!hmiINIAddItemDecimal(&profile, "Number", 9876, 8, 10)) return 12;
    if (!hmiINIAddItemDecimal(&profile, "Mask", 0x1234, 8, 16)) return 13;
    if (!hmiINIClose(&profile)) return 14;
    puts("HMI configuration passed");
    return 0;
}
