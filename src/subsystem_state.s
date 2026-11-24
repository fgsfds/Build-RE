# Reconstructed 2026-11-24 from the stored globals and their DOS consumers.
# SUBSYSTEM_STATE_GROUP selects one independently proved contribution.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if SUBSYSTEM_STATE_GROUP == 0
_SoftwareErrorStarted:
    .long 0  # first-open flag.
_SoftwareErrorHandle:
    .long 0  # file descriptor.
.endif

.if SUBSYSTEM_STATE_GROUP == 1
_CONTROL_GamePadPresent:
    .long 0  # gamepad present flag.
_CONTROL_MouseEnabled:
    .long 0  # mouse enabled flag.
_CONTROL_JoystickEnabled:
    .long 0  # joystick enabled flag.
_CONTROL_JoystickPort:
    .byte 0  # Observed selector byte; the following three bytes stay unproved.
.endif

.if SUBSYSTEM_STATE_GROUP == 2
_locked:
    .long 0  # debug initialization lock flag.
.endif

.if SUBSYSTEM_STATE_GROUP == 3
_entry:
    .long 0  # sample service reentry flag.
_locked:
    .long 0  # sample service lock flag.
.endif

.if SUBSYSTEM_STATE_GROUP == 4
_entry:
    .long 0  # sequence service reentry flag.
_locked:
    .long 0  # sequence service lock flag.
.endif

ps_module_end:
