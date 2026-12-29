/* MemCheck's two preserved wrappers return through the initializer's epilogue. */
#include "MCOPS.H"

extern struct mc_allocation *mc_active_record;
extern uint32 mc_last_source, mc_limit;

/* LEAVE has no frame. ENTER takes its operation on the stack. */
void mc_ensure_initialized(void);
#pragma aux mc_ensure_initialized frame modify exact [eax]
void mc_enter_preserved(uint8);
#pragma aux mc_enter_preserved frame modify exact [eax]
void mc_leave_preserved(void);
#pragma aux mc_leave_preserved frame modify exact [eax]

void mc_ensure_initialized(void)
{
    if (!mc_initialized)
        mc_initialize_runtime();
}

void __pascal mc_enter(uint8 operation)
{
    if (mc_heap_pending) {
        int idle = !mc_heap_busy;
        if (idle)
            mc_set_heap_mode(0);
    }
    mc_operation = operation;
    ++mc_depth;
    if (mc_enabled && mc_depth == 1) {
        mc_last_operation = operation;
        mc_active_record = 0;
        mc_last_source = 0;
        mc_begin_operation();
    }
}

void mc_leave(void)
{
    if (mc_enabled && mc_depth == 1) {
        if (mc_suppressed)
            --mc_suppressed;
        if (!mc_suppressed)
            mc_limit = 0;
        mc_end_operation();
    }
    if (mc_depth)
        --mc_depth;
    if (!mc_depth && mc_heap_pending)
        mc_set_heap_mode(1);
}

void mc_enter_preserved(uint8 operation)
{
    mc_enter(operation);
}

void mc_leave_preserved(void)
{
    mc_leave();
}
