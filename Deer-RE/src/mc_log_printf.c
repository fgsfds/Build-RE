/* Restored from the pinned MemCheck settings/logging instructions; see docs/RDH.md. */
#include "MCTEXT.H"

typedef unsigned char uint8;
typedef unsigned short uint16;
typedef unsigned uint32;
extern unsigned char mc_flags0;
extern unsigned char mc_flags1;
extern unsigned char mc_flags2;
extern unsigned short mc_far_extent;
extern unsigned short mc_near_extent;
extern unsigned short mc_danger_zone;
extern unsigned short mc_scan_frequency;
extern unsigned char mc_fill_character;
extern unsigned char mc_code_writes;
extern unsigned char mc_search_heap;
extern char * mc_environment;
extern char * mc_log_filename;
extern void * mc_log_stream;
extern unsigned char mc_log_initialized;
extern int mc_argc;
extern char ** mc_argv;
extern unsigned mc_stack_top;
extern unsigned mc_stack_bottom;
extern unsigned char mc_stack_state;
extern unsigned mc_max_memory;
struct exception_vector {uint8 vector;char reserved[6];};
extern struct exception_vector mc_exception_vectors[];
extern char mc_fallback_stream[];

int mc_put_string(const char *,void *);
#pragma aux mc_put_string modify exact [eax edx]
void *mc_open_stream(const char *,const char *);
#pragma aux mc_open_stream modify exact [eax edx]
int mc_close_stream(void *);
#pragma aux mc_close_stream modify exact [eax]
int mc_flush_stream(void *);
#pragma aux mc_flush_stream modify exact [eax edx]
int __cdecl mc_format(char *,const char *,...);
int __cdecl mc_print_stream(void *,const char *,...);
int mc_format_arguments(char *,const char *,char **);
#pragma aux mc_format_arguments modify exact [eax edx ebx]
uint32 mc_time(uint32 *);
#pragma aux mc_time modify exact [eax]
char *mc_time_text(uint32 *);
#pragma aux mc_time_text modify exact [eax edx]
char *mc_copy_text(char *,const char *);
#pragma aux mc_copy_text modify exact [eax edx]
char *mc_append_text(char *,const char *);
#pragma aux mc_append_text modify exact [eax edx]
void mc_banner(void);
#pragma aux mc_banner modify exact [eax ebx ecx edx]
uint32 __pascal mc_stack_metric(uint32);
uint32 mc_error_bits(void);
#pragma aux mc_error_bits modify exact [eax]
char *__pascal mc_error_name(uint32);
#pragma aux (__pascal) mc_error_name modify exact [eax]
uint32 mc_log_noop(void);
#pragma aux mc_log_noop modify exact [eax]
void __pascal mc_log_indent(const char *,void *);
#pragma aux (__pascal) mc_log_indent modify exact [eax edx ebx]
void __pascal mc_log_detail(const char *,void *);
#pragma aux (__pascal) mc_log_detail modify exact [eax edx ebx]
void *__pascal mc_log_open(const char *);
#pragma aux (__pascal) mc_log_open modify exact [eax edx]
void mc_log_settings(void);
#pragma aux mc_log_settings modify exact [eax ebx ecx edx]
int mc_log_close(void);
#pragma aux mc_log_close modify exact [eax]
int __cdecl mc_log_printf(const char *,...);
void __pascal mc_log_write(const char *);
int mc_log_flush(void);
#pragma aux mc_log_flush modify exact [eax edx]
uint8 __pascal mc_log_autoflush(uint8);
#pragma aux (__pascal) mc_log_autoflush value [al] modify exact [eax]
void mc_log_summary(void);
#pragma aux mc_log_summary modify exact [eax ebx ecx edx]

/* FLUSH reuses the return instruction at the end of PRINTF. */
extern int log_enabled(int);
#pragma aux log_enabled = parm [eax] value [eax] modify exact [];

int __cdecl mc_log_printf(const char *format, ...)
{
    char buffer[256];
    char *arguments;
    int enabled = (mc_flags1 & 16) != 0;
    if (!enabled)
        return 1;
    if (!mc_log_initialized)
        mc_log_settings();
    if (mc_log_stream) {
        arguments = (char *)&format + sizeof(format);
        mc_format_arguments(buffer, format, &arguments);
        /* The runtime clears its vararg cursor before writing the text. */
        *(char *volatile *)&arguments = 0;
        mc_print_stream(mc_log_stream, mc_text_log_line, buffer);
        if (mc_flags1 & 32)
            mc_log_flush();
    }
    return mc_log_stream == 0;
}

void __pascal mc_log_write(const char *text)
{
    int enabled = (mc_flags1 & 16) != 0;
    if (enabled) {
        if (!mc_log_initialized)
            mc_log_settings();
        if (mc_log_stream) {
            mc_print_stream(mc_log_stream, mc_text_log_line, text);
            if (mc_flags1 & 32)
                mc_log_flush();
        }
    }
}

int mc_log_flush(void)
{
    int enabled = log_enabled((mc_flags1 & 16) != 0);
    if (enabled && mc_log_stream)
        enabled = mc_flush_stream(mc_log_stream);
    return enabled;
}
