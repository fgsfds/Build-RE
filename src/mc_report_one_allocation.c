#include "MCLEAK.H"

enum operation {
#define MC_OPERATION(name) op_##name,
#include "MCNAMES.H"
#undef MC_OPERATION
};

extern char *mc_operation_names[];
extern uint8 mc_severity;
extern uint32 mc_leaked_bytes, mc_total_removed;
extern char *mc_buffer_role, *mc_msg_allocation;
extern char *mc_msg_leak1, *mc_msg_leak2, *mc_msg_leak3;

char *__pascal mc_record_text(struct mc_allocation *);
#pragma aux (__pascal) mc_record_text modify exact [eax ebx ecx edx]
void __pascal mc_raise(uint32);
#pragma aux (__pascal) mc_raise modify exact [eax ecx]
uint32 __pascal mc_check_guards(struct mc_allocation *, const char *, uint8);
#pragma aux (__pascal) mc_check_guards modify exact [eax ebx ecx edx]
void __cdecl mc_report(const char *, ...);
#pragma aux (__cdecl) mc_report modify exact [eax ecx edx]
uint32 __pascal mc_is_free_operation(uint8);
#pragma aux (__pascal) mc_is_free_operation modify exact [eax]
uint32 __pascal mc_reportable_record(struct mc_allocation *);
#pragma aux (__pascal) mc_reportable_record modify exact [eax edx ebx]

uint32 mc_report_one_allocation(void)
{
    uint32 status = mc_check_guards(mc_active_record, mc_buffer_role, mc_report_phase);
    uint32 bytes, reportable;
    uint8 operation;

    if (mc_report_phase == 1) {
        bytes = mc_active_record->size - 2 * mc_guard_width;
        /* The diagnostic names the operation that should have released the resource. */
        if ((uint8)mc_active_record->flags == op_mc_register)
            operation = op_mc_unregister;
        else if ((uint8)mc_active_record->flags == op_fopen)
            operation = op_fclose;
        else if ((uint8)mc_active_record->flags == op__fsopen)
            operation = op_fclose;
        else if ((uint8)mc_active_record->flags == op_new)
            operation = op_delete;
        else
            operation = op_free;

        reportable = mc_reportable_record(mc_active_record);
        if (reportable) {
            mc_raise(5);
            mc_report(mc_msg_allocation, mc_operation_names[operation],
                      mc_record_text(mc_active_record));
            ++mc_leak_count;
            if (mc_leak_count == 1 && !(mc_active_record->flags & 0x100)) {
                mc_severity = 3;
                mc_report(mc_msg_leak1);
                mc_report(mc_msg_leak2);
                mc_report(mc_msg_leak3);
            }
            if (mc_is_free_operation(operation))
                mc_leaked_bytes += bytes;
        } else if (operation == op_free) {
            mc_total_removed += bytes;
        }
        status |= reportable;
    }
    return status;
}
