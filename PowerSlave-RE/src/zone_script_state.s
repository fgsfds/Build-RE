# Reconstructed 2026-11-24 from zone and script state consumers.
# RUNTIME_STATE_GROUP selects one independently bounded contribution.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if RUNTIME_STATE_GROUP == 0
_MemoryZone:
    .fill 8, 4, 0  # Null zone pointers.
.endif

.if RUNTIME_STATE_GROUP == 1
_ScriptGrabbed:
    .long 0
_currentsection:
    .long 0  # Null section pointer.
_scriptsaveactive:
    .long 0
.endif

ps_module_end:
