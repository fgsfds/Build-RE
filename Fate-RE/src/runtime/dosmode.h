#ifndef RUNTIME_DOSMODE_H
#define RUNTIME_DOSMODE_H

typedef union {
    unsigned long value;
    unsigned char bytes[4];
} DescriptorMode;

/* The 9.5b writer uses only the mode word. Its compiler predates the
 * push/pop packing syntax used for the shared descriptor table. */
#ifndef FATE_WATCOM95
#pragma pack(push, 1)
typedef struct {
    unsigned long count;
    DescriptorMode modes[20];
    DescriptorMode *mode_table;
} DescriptorDefaults;
#pragma pack(pop)
typedef char descriptor_defaults_size_check[sizeof(DescriptorDefaults) == 88 ? 1 : -1];
extern DescriptorDefaults descriptor_defaults;
#endif

#endif
