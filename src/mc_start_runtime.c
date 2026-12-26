/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCRUN.H"

void __pascal mc_start_runtime(const char *file, uint32 line, uint32 configuration)
{
    uint32 status;
    if (configuration)
        mc_apply_runtime_setting(configuration);
    if (++mc_reference_count != 1)
        return;
    mc_initialized = 1;
    mc_initialize_runtime();
    if (mc_flags1 & 8)
        mc_stack_state |= 1;
    if (mc_scan_frequency)
        mc_stack_state |= 8;
    if (mc_flags0 & 1) {
        mc_last_operation = 0;
        mc_initial_file = file;
        mc_file = file;
        mc_initial_line = line;
        mc_line = line;
        ++mc_depth;
        ++mc_callback_depth;
        mc_initialization_callback();
        --mc_callback_depth;
        if (!mc_brand_id) {
            mc_report(mc_msg_brand);
            mc_error_bits_value = (uint32)-1;
            return;
        }
        mc_flags0 &= 0xe3;
        mc_flags0 |= 4;
        if (mc_get_environment(mc_s_8129))
            mc_flags2 &= ~1;
        if ((mc_flags2 & 1) && mc_exception_handler)
            mc_install_exception_handler(mc_exception_handler);
        if (mc_stack_state & 1)
            mc_fill_stack();
        if (mc_allocation_callback)
            mc_allocation_callback(0, 0);
        status = mc_tree_open(22, (mc_flags1 & 2) != 0, mc_tree_directory, mc_tree_pool);
        if (status) {
            if (status == 7)
                mc_report(mc_msg_directory);
            else {
                mc_raise(9);
                mc_report(mc_msg_tree, mc_context(), mc_s_8134, status);
            }
            return;
        }
        if (mc_tree_disk_rocket() && (mc_flags1 & 1))
            mc_report(mc_msg_disk_warning);
        mc_runtime_label(mc_s_8146);
        mc_report(mc_msg_active, 3, 0x50, mc_brand_label);
        mc_enabled = (mc_flags0 & 1) != 0;
        mc_reset_far_null();
        mc_reset_near_null();
        if (mc_suppressed)
            mc_set_source(file, line);
        mc_enter(0);
        mc_leave();
        --mc_depth;
    } else if (mc_exception_handler && mc_keep_exception_handler)
        mc_install_exception_handler(mc_exception_handler);
}
