/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCDIAG.H"
#include "MCTEXT.H"

int __cdecl mc_log_printf(const char *, ...);
#pragma aux (__cdecl) mc_log_printf modify exact [eax ecx edx]
int mc_log_flush(void);
#pragma aux mc_log_flush modify exact [eax edx]
void mc_log_summary(void);
#pragma aux mc_log_summary modify exact [eax ebx ecx edx]
void mc_exception_context(void);
#pragma aux mc_exception_context modify exact [eax ebx ecx edx]
uint32 mc_logging_enabled(void);
#pragma aux mc_logging_enabled modify exact [eax]
uint32 mc_is_suppressed(void);
#pragma aux mc_is_suppressed modify exact [eax]
char *mc_current_file(void);
#pragma aux mc_current_file modify exact [eax]
uint32 mc_current_line(void);
#pragma aux mc_current_line modify exact [eax]
uint32 __pascal mc_dump_stack(const char *);
#pragma aux (__pascal) mc_dump_stack modify exact [eax ebx ecx edx]
void __cdecl mc_runtime_label(const char *, ...);
#pragma aux (__cdecl) mc_runtime_label modify exact [eax]
void mc_exception_report(void);
#pragma aux mc_exception_report modify exact [eax ecx edx]

void mc_exception_report(void)
{
    mc_log_flush();
    mc_set_source(mc_text_exception_source, 139);
    mc_console_printf(mc_text_exception_begin);
    mc_set_source(mc_text_exception_source, 149);
    mc_console_printf(mc_text_exception, (uint32)mc_exception_cs, mc_exception_ip,
                      mc_exception_number);
    mc_exception_context();
    mc_log_printf(mc_text_fault_address, (uint32)mc_exception_cs, mc_exception_ip);
    if (mc_logging_enabled()) {
        mc_set_source(mc_text_exception_source, 157);
        mc_console_printf(mc_text_fault_location, mc_is_suppressed() ? mc_text_at : mc_text_after,
                          mc_current_file(), mc_current_line());
    }
    mc_dump_registers();
    mc_set_source(mc_text_exception_source, 161);
    mc_dump_stack(mc_text_trace_title);
    mc_log_flush();
    mc_set_source(mc_text_exception_source, 164);
    mc_console_printf(mc_text_exception_end);
    mc_log_summary();
    mc_runtime_label(mc_text_exception_line, mc_text_chained);
}
