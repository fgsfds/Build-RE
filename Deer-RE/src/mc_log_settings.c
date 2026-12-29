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
extern void * mc_log_stream;
extern unsigned char mc_log_initialized;
extern int mc_argc;
extern char ** mc_argv;
extern unsigned mc_stack_top;
extern unsigned mc_stack_bottom;
struct exception_vector {uint8 vector;char reserved[6];};
extern struct exception_vector mc_exception_vectors[];
extern char mc_fallback_stream[];

int mc_put_string(const char *,void *);
#pragma aux mc_put_string modify exact [eax edx]
int __cdecl mc_format(char *,const char *,...);
#pragma aux (__cdecl) mc_format modify exact [eax]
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
void __pascal mc_log_indent(const char *,void *);
#pragma aux (__pascal) mc_log_indent modify exact [eax edx ebx]
void __pascal mc_log_detail(const char *,void *);
#pragma aux (__pascal) mc_log_detail modify exact [eax edx ebx]
void *__pascal mc_log_open(const char *);
#pragma aux (__pascal) mc_log_open modify exact [eax edx]
void mc_log_settings(void);
#pragma aux mc_log_settings modify exact [eax ebx ecx edx]
int mc_log_flush(void);
#pragma aux mc_log_flush modify exact [eax edx]

/* Keep the argument vector in EBX across the indexed load. This is a register
 * constraint only. The two loops use independent induction variables. */
char **argument_vector(char **);
#pragma aux argument_vector = parm nomemory [ebx] value [ebx] modify exact nomemory [];

void mc_log_settings(void)
{
    uint32 timestamp;
    char small[12], frequency[20], danger[20], buffer[200];
    int vector_index, argument_index, logging;
    if (!(logging = (mc_flags1 & 16) != 0))
        return;
    mc_log_initialized = 1;
    mc_log_stream = mc_log_open(mc_text_write_mode);
    if (!mc_log_stream) {
        mc_log_stream = mc_fallback_stream;
        return;
    }
    timestamp = mc_time(0);
    mc_format(buffer, mc_text_run_start, mc_time_text(&timestamp));
    mc_put_string(buffer, mc_log_stream);
    mc_log_indent(mc_text_settings, mc_log_stream);
    if (mc_argv) {
        mc_format(buffer, mc_text_program, mc_argv[0]);
        mc_log_indent(buffer, mc_log_stream);
        if (mc_argc > 1) {
            mc_log_detail(mc_text_command_line, mc_log_stream);
            for (argument_index = 1; argument_index < mc_argc; argument_index++) {
                mc_put_string(mc_text_space, mc_log_stream);
                mc_put_string(argument_vector(mc_argv)[argument_index], mc_log_stream);
            }
            mc_put_string(mc_text_newline, mc_log_stream);
        }
        mc_format(buffer, mc_text_compiler, mc_text_compiler_name, mc_text_flat);
        mc_log_detail(buffer, mc_log_stream);
    }
    mc_format(buffer, mc_text_executable, mc_text_protected_mode);
    mc_log_detail(buffer, mc_log_stream);
    mc_log_indent(mc_text_null_checks, mc_log_stream);
    mc_format(buffer, mc_text_far_check, (mc_flags0 & 8) ? mc_text_on : mc_text_off,
              (unsigned)mc_far_extent);
    mc_log_detail(buffer, mc_log_stream);
    mc_format(buffer, mc_text_near_check, (mc_flags0 & 16) ? mc_text_on : mc_text_off,
              (unsigned)mc_near_extent);
    mc_log_detail(buffer, mc_log_stream);
    mc_log_indent(mc_text_stack_settings, mc_log_stream);
    mc_format(buffer, mc_text_stack_length, mc_stack_top - mc_stack_bottom, mc_stack_top - mc_stack_bottom,
              (mc_flags0 & 32) ? mc_text_yes : mc_text_no);
    mc_log_detail(buffer, mc_log_stream);
    mc_format(buffer, mc_text_stack_profile, (mc_flags1 & 8) ? mc_text_yes : mc_text_no);
    mc_log_detail(buffer, mc_log_stream);
    if (mc_flags1 & 8) {
        mc_format(danger, mc_text_byte_count, (unsigned)mc_danger_zone);
        mc_format(frequency, mc_text_number, (unsigned)mc_scan_frequency);
    } else {
        mc_copy_text(danger, mc_text_unavailable);
        mc_copy_text(frequency, mc_text_unavailable);
    }
    mc_format(buffer, mc_text_danger, danger, frequency);
    mc_log_detail(buffer, mc_log_stream);
    mc_format(buffer, mc_text_validation, (mc_flags1 & 128) ? mc_text_on : mc_text_off);
    mc_log_indent(buffer, mc_log_stream);
    if (mc_flags1 & 128) {
        mc_format(buffer, mc_text_heap_search, mc_search_heap ? mc_text_yes : mc_text_no,
                  mc_code_writes ? mc_text_yes : mc_text_no);
        mc_log_detail(buffer, mc_log_stream);
    }
    mc_log_indent(mc_text_miscellaneous, mc_log_stream);
    mc_format(buffer, mc_text_logging, (mc_flags0 & 64) ? mc_text_on : mc_text_off,
              (mc_flags0 & 2) ? mc_text_on : mc_text_off,
              (mc_flags1 & 32) ? mc_text_commit : mc_text_cache);
    mc_log_detail(buffer, mc_log_stream);
    mc_format(buffer, mc_text_environment, mc_environment, (mc_flags1 & 1) ? mc_text_disk : mc_text_memory);
    mc_log_detail(buffer, mc_log_stream);
    mc_format(buffer, mc_text_clear_on_free, (mc_flags0 & 128) ? mc_text_yes : mc_text_no,
              (unsigned)mc_fill_character);
    mc_log_detail(buffer, mc_log_stream);
    mc_format(buffer, mc_text_exceptions, (mc_flags2 & 1) ? mc_text_on : mc_text_off);
    mc_log_indent(buffer, mc_log_stream);
    mc_copy_text(buffer, mc_text_vectors);
    vector_index = 0;
    while (mc_exception_vectors[vector_index].vector != 255) {
        mc_format(small, mc_text_vector, (unsigned)mc_exception_vectors[vector_index].vector);
        mc_append_text(buffer, small);
        ++vector_index;
    }
    if (!vector_index)
        mc_append_text(buffer, mc_text_none);
    mc_append_text(buffer, mc_text_newline);
    mc_log_detail(buffer, mc_log_stream);
    mc_banner();
    mc_log_indent(mc_text_divider, mc_log_stream);
    if (mc_flags1 & 32)
        mc_log_flush();
}
