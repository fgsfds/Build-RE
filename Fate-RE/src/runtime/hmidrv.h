#ifndef FATE_HMIDRV_H
#define FATE_HMIDRV_H

/* Both the driver loader and detector read a 44-byte directory header,
   followed by a 48-byte entry header before each image. */
typedef struct {
    char reserved[32];
    unsigned long entry_count;
    char tail[8];
} DriverFileHeader;

typedef struct {
    char reserved[36];
    unsigned long size, id;
    unsigned char reserved44, flags;
    char tail[2];
} DriverEntryHeader;

typedef struct {
    unsigned long fields[3];
    union {
        unsigned long address;
        unsigned short low;
    } physical;
} DriverExchange;

typedef void *allocate_hook_type(unsigned);
#pragma aux allocate_hook_type parm [eax] value [eax] modify exact [eax];
typedef void release_hook_type(void *, unsigned);
#pragma aux release_hook_type parm [eax] [edx] modify exact [eax edx];

#pragma pack(1)
typedef struct {
    unsigned char flags;
    unsigned char reserved[3];
    char directory[128];
    char path[128];
    /* Each subsystem uses its own view of the same five driver instances. */
    void *drivers[5];
    DriverExchange exchange;
    DriverFileHeader header;
    DriverEntryHeader entry;
    allocate_hook_type *allocate;
    release_hook_type *release;
} AudioSystem;

typedef union {
    void __far *pointer;
    struct {
        unsigned long offset;
        unsigned short selector, padding;
    } address;
} DriverAddress;

/* read_driver_command_table copies 0x6a bytes and installs the four
   selectors at 0x44, 0x4c, 0x54 and 0x5c. The split of the unused prefix
   is inferred from WCC's initialized DATA records. Its meaning is unknown. */
typedef struct {
    unsigned char reserved[0x20];
    unsigned long reserved20, reserved24, reserved28, reserved2c;
    unsigned long reserved30, reserved34, reserved38;
    unsigned char reserved3c;
    unsigned char flags;
    unsigned short reserved3e;
    DriverAddress table0, table1, table2, table3;
    unsigned long reserved60;
    unsigned long driver_record;
    unsigned short tail;
} DriverCommands;

typedef struct {
    unsigned char flags;
    unsigned char reserved[3];
    char directory[128];
    char path[128];
    DriverFileHeader header;
    DriverEntryHeader entry;
    DriverCommands commands;
    unsigned short pad;
    DriverCommands *active_commands;
    DriverAddress data, code;
    long file, active_offset;
    unsigned long entry_index, memory_handle, linear_base;
} AudioDetector;
#pragma pack()

extern char driver_state_start[], driver_state_end[];
extern AudioSystem audio_system;
extern AudioDetector audio_detector;
extern const char *audio_errors[24];
extern unsigned long dma_count_ports[8];
extern void (*audio_driver_services[5])(void);

#endif
