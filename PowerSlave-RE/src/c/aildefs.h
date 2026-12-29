#ifndef PS_AILDEFS_H
#define PS_AILDEFS_H

/* Miles 3.02 shares driver settings and opaque handles between the
 * trace entry points, digital sample service and XMIDI service. */
typedef struct _DIG_DRIVER DIG_DRIVER;
typedef struct _SAMPLE SAMPLE;
typedef struct _MDI_DRIVER MDI_DRIVER;
typedef struct _SEQUENCE SEQUENCE;

typedef void (__cdecl *TimerCallback)(void);
typedef void (__cdecl *EOS_CB)(SAMPLE *);
typedef long (__cdecl *EventTrap)(void *, SEQUENCE *, long, long, long);
typedef long (__cdecl *TimbreTrap)(void *, long, long);

typedef struct {
    short AX, BX, CX, DX, SI, DI;
} VDI_CALL;

#pragma pack(1)
typedef struct {
    short IO;
    short IRQ;
    short DMA_8_bit;
    short DMA_16_bit;
    long IO_reserved[4];
} IO_PARMS;
#pragma pack()

typedef struct {
    char device_name[128];
    char driver_name[128];
    IO_PARMS IO;
} AIL_INI;

typedef char DriverConfigLayout[sizeof(VDI_CALL) == 12 && sizeof(IO_PARMS) == 24 && sizeof(AIL_INI) == 280 ? 1 : -1];

#endif
