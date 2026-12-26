/* MemCheck's two preserved wrappers return through the initializer's epilogue. */
typedef unsigned char uint8;
typedef unsigned uint32;

struct mc_allocation;
extern struct mc_allocation *mc_active_record;
extern uint8 mc_enabled, mc_depth, mc_suppressed, mc_initialized;
extern uint8 mc_operation, mc_last_operation;
extern uint32 mc_heap_pending, mc_heap_busy, mc_last_source, mc_limit;

void mc_initialize_runtime(void);
#pragma aux mc_initialize_runtime modify exact [eax ebx ecx edx]
void __pascal mc_set_heap_mode(uint32);
#pragma aux (__pascal) mc_set_heap_mode modify exact [eax ebx ecx edx]
void mc_begin_operation(void);
#pragma aux mc_begin_operation modify exact [eax ebx ecx edx]
void mc_end_operation(void);
#pragma aux mc_end_operation modify exact [eax ebx ecx edx]

/* LEAVE has no frame. ENTER takes its operation on the stack. */
void mc_ensure_initialized(void);
#pragma aux mc_ensure_initialized frame modify exact [eax]
void __pascal mc_enter(uint8);
#pragma aux (__pascal) mc_enter modify exact [eax ebx ecx edx]
void mc_leave(void);
#pragma aux mc_leave modify exact [eax ebx ecx edx]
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
