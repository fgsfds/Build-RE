/* Initial runtime values. The packed layout follows the stored DOS data. */
#pragma pack(push, 1)
typedef struct {
    /* The exact DATA image includes the gap after the two hook flags.
       WLINK supplies this alignment in the conventional build. */
    unsigned short control_alignment;
    unsigned short heap_hook;
    unsigned short initial_stack_selector;
    char stack_overflow_message[18];
} RuntimeDefaults;
#pragma pack(pop)

#pragma data_seg("_DATA", "DATA")
RuntimeDefaults runtime_defaults = {
    0, 0,
    0, "Stack Overflow!\r\n"
};
#pragma data_seg()
typedef char runtime_defaults_size_check[sizeof(RuntimeDefaults) == 24 ? 1 : -1];
