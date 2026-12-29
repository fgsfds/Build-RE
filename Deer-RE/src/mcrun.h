/* MemCheck bootstrap and shutdown. The override stores in RDH are byte
 * or word fields even when their addresses are four bytes apart. */
#ifndef MC_RUN_H
#define MC_RUN_H

typedef unsigned char uint8;
typedef unsigned short uint16;
typedef unsigned uint32;

struct mc_allocation;
typedef void __cdecl mc_record_callback(uint32, struct mc_allocation *);
typedef int __cdecl mc_message_callback(const char *);
typedef void runtime_callback(void);
#pragma aux runtime_callback modify exact [eax ebx ecx edx]

extern uint8 mc_flags0, mc_flags1, mc_flags2, mc_trace_flags, mc_extra_flags;
extern uint8 mc_stack_state, mc_enabled, mc_initialized, mc_reference_count, mc_stop_busy;
extern uint8 mc_depth, mc_callback_depth, mc_last_operation, mc_suppressed;
extern uint8 mc_search_heap, mc_code_writes, mc_keep_exception_handler;
extern uint8 mc_override_autoinit, mc_override_profile, mc_override_validation;
extern uint8 mc_override_logging, mc_override_trace, mc_override_flush;
extern uint16 mc_override_frequency, mc_override_danger, mc_scan_frequency, mc_danger_zone;
extern uint32 mc_stack_bottom, mc_stack_danger, mc_danger_bytes;
extern mc_message_callback *mc_message_handler;
extern uint32 mc_exception_handler, mc_error_bits_value;
extern uint32 mc_environment_tries, mc_initial_line, mc_line;
extern uint16 mc_tree_pool, mc_brand_id;
extern const char *mc_initial_file, *mc_file;
extern mc_record_callback *mc_allocation_callback;
extern runtime_callback *mc_initialization_callback, *mc_final_callback;
extern char *mc_environment, mc_brand_label[], mc_tree_directory[];
extern char *mc_msg_brand, *mc_msg_active, *mc_msg_disk_warning, *mc_msg_directory, *mc_msg_tree;
extern char mc_s_811c[], mc_s_8121[], mc_s_8129[], mc_s_8134[], mc_s_8146[];

char *mc_get_environment(const char *);
#pragma aux mc_get_environment modify exact [eax]
uint32 mc_has_environment(void);
#pragma aux mc_has_environment modify exact [eax]
void mc_initialize_runtime(void);
#pragma aux mc_initialize_runtime modify exact [eax ebx ecx edx]
void __pascal mc_start_runtime(const char *file, uint32 line, mc_message_callback *handler);
#pragma aux (__pascal) mc_start_runtime modify exact [eax ebx ecx edx]
uint32 mc_stop_runtime(void);
#pragma aux mc_stop_runtime modify exact [eax ebx ecx edx]

void mc_bootstrap_reset(void);
#pragma aux mc_bootstrap_reset modify exact [eax ebx ecx edx]
void __cdecl mc_parse_options(void *);
void mc_post_start(void);
#pragma aux mc_post_start modify exact [eax ebx ecx edx]
void mc_bootstrap_noop(void);
#pragma aux mc_bootstrap_noop modify exact []
mc_message_callback *__pascal mc_set_message_handler(mc_message_callback *);
void __pascal mc_message(const char *);
void __pascal mc_install_exception_handler(uint32);
void mc_fill_stack(void);
#pragma aux mc_fill_stack modify exact [eax ebx ecx edx]
void __cdecl mc_runtime_label(const char *, ...);
void __pascal mc_set_source(const char *, uint32);
#pragma aux (__pascal) mc_set_source modify exact [eax ebx ecx edx]
void mc_reset_near_null(void);
#pragma aux mc_reset_near_null modify exact []
void mc_reset_far_null(void);
#pragma aux mc_reset_far_null modify exact []

void __pascal mc_raise(uint32);
char *mc_context(void);
#pragma aux mc_context modify exact [eax ebx ecx edx]
void __cdecl mc_report(const char *, ...);
void __pascal mc_enter(uint8);
#pragma aux (__pascal) mc_enter modify exact [eax ebx ecx edx]
void mc_leave(void);
#pragma aux mc_leave modify exact [eax ebx ecx edx]
uint32 __pascal mc_tree_open(uint32 size, uint32 mode, const char *prefix, uint16 pool);
#pragma aux (__pascal) mc_tree_open modify exact [eax ebx ecx edx]
void mc_tree_close(void);
#pragma aux mc_tree_close modify exact [eax]
uint32 mc_tree_disk_rocket(void);
#pragma aux mc_tree_disk_rocket modify exact [eax]
uint32 __pascal mc_report_allocations(uint8);
void mc_log_summary(void);
int mc_log_close(void);
void mc_restore_vectors(void);
#pragma aux mc_restore_vectors modify exact [eax ebx ecx edx]

#endif
