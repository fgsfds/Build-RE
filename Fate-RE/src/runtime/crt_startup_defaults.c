/* DOS startup follows the standard streams. The three leading bytes
 * align the dynamic end pointer in the original DATA group. */
unsigned char startup_alignment[3] = {0};
unsigned _dynend = 0;
unsigned _curbrk = 0;
char *_LpCmdLine = 0;
char *_LpPgmName = 0;
unsigned _psp = 0;
unsigned _STACKLOW = 0;
unsigned _STACKTOP = 0;
unsigned long argument_workspace_size = 0;
unsigned char *argument_workspace_end = 0;
int pending_console_char = 0;
unsigned console_reserved = 0;
unsigned exec_in_progress = 0;
unsigned char _no87 = 0;
unsigned char extender_reserved = 0;
unsigned char _Extender = 0;
unsigned char _ExtenderSubtype = 0;
unsigned char _X32VM = 0;
/* The environment selector is the high word of this 16:32 pointer. */
char __far *_Envptr = 0;
unsigned char _osmajor = 0;
unsigned char _osminor = 0;

/* The x87 exception callback initially points at the empty CRT return.
 * The following storage is shared by the extender and FPU startup. */
extern void crt_argument_noop(void);
void (*exception_hook)(void) = crt_argument_noop;
unsigned char fpu_padding[3] = {0};
unsigned char extender_config[64] = {0};
unsigned long saved_vector_offset = 0;
unsigned short saved_vector_selector = 0;
unsigned short saved_msw_bits = 0;
unsigned char fpu_handler_installed = 0;
unsigned char timer_alignment[3] = {0};
