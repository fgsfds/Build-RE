/* Restored from MemCheck's checked strcat wrapper in RDH. */
typedef unsigned char uint8;
typedef unsigned uint32;
struct mc_allocation;
extern char *mc_destination_role, *mc_source_role;
void __pascal mc_enter(uint8 operation);
#pragma aux (__pascal) mc_enter modify exact [eax ebx ecx edx]
uint8 mc_slow_active(void);
#pragma aux mc_slow_active value [al] modify exact [eax]
uint32 __pascal mc_check_small_pointer(uint32, const char *, uint32);
uint32 mc_string_length(const char *);
#pragma aux mc_string_length modify exact [eax]
uint32 __pascal mc_check_buffers(uint32, uint32, uint32, uint32, uint32, struct mc_allocation *);
char *mc_raw_append(char *, const char *);
#pragma aux mc_raw_append modify exact [eax edx]
void mc_leave(void);
#pragma aux mc_leave modify exact [eax ebx ecx edx]

char *mc_append_text(char *, const char *);
#pragma aux mc_append_text modify exact [eax edx]

char *mc_append_text(char *destination, const char *source)
{
    char *result;
    mc_enter(0x16);
    if (mc_slow_active() &&
        !mc_check_small_pointer((uint32)destination, mc_destination_role, 1) &&
        !mc_check_small_pointer((uint32)source, mc_source_role, 0)) {
        uint32 length = mc_string_length(destination);
        uint32 source_length = mc_string_length(source);
        length = length + source_length + 1;
        mc_check_buffers((uint32)destination, (uint32)source, length, 4, 0x16, 0);
    }
    result = mc_raw_append(destination, source);
    mc_leave();
    return result;
}
