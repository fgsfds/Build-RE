/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCDIAG.H"
#include "MCTEXT.H"

void mc_dump_registers(void)
{
    mc_set_source(mc_text_exception_source, 92);
    mc_console_printf(mc_text_eax_ebx_ecx, mc_registers.eax, mc_registers.ebx, mc_registers.ecx);
    mc_set_source(mc_text_exception_source, 95);
    mc_console_printf(mc_text_edx_esi_edi, mc_registers.edx, mc_registers.esi, mc_registers.edi);
    mc_set_source(mc_text_exception_source, 98);
    mc_console_printf(mc_text_eip_esp_ebp, mc_exception_ip, mc_registers.esp, mc_registers.ebp);

    mc_set_source(mc_text_exception_source, 101);
    mc_console_printf(mc_text_cs, (uint32)mc_registers.cs, mc_selector_description(mc_registers.cs));
    mc_set_source(mc_text_exception_source, 104);
    mc_console_printf(mc_text_ds, (uint32)mc_registers.ds, mc_selector_description(mc_registers.ds));
    mc_set_source(mc_text_exception_source, 107);
    mc_console_printf(mc_text_es, (uint32)mc_registers.es, mc_selector_description(mc_registers.es));
    mc_set_source(mc_text_exception_source, 110);
    mc_console_printf(mc_text_fs, (uint32)mc_registers.fs, mc_selector_description(mc_registers.fs));
    mc_set_source(mc_text_exception_source, 113);
    mc_console_printf(mc_text_gs, (uint32)mc_registers.gs, mc_selector_description(mc_registers.gs));
    mc_set_source(mc_text_exception_source, 116);
    mc_console_printf(mc_text_ss, (uint32)mc_registers.ss, mc_selector_description(mc_registers.ss));

    /* Report O, D, I, T, S, Z, A, P and C with the original volatile byte reads. */
    mc_set_source(mc_text_exception_source, 119);
    mc_console_printf(mc_text_flags,
                      (mc_registers.flags.bytes.high & 8) != 0,
                      (mc_registers.flags.bytes.high & 4) != 0,
                      (mc_registers.flags.bytes.high & 2) != 0,
                      (mc_registers.flags.bytes.high & 1) != 0,
                      (mc_registers.flags.bytes.low & 128) != 0,
                      (mc_registers.flags.bytes.low & 64) != 0,
                      (mc_registers.flags.bytes.low & 16) != 0,
                      (mc_registers.flags.bytes.low & 4) != 0,
                      (mc_registers.flags.bytes.low & 1) != 0);
}
