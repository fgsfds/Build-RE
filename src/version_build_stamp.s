# Original build date/time shown by the version status-message path.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
version_build_stamp:
.if BUILD_STAMP_VARIANT == 0
    .asciz "Dec 04 1996 11:00:53"
.elseif BUILD_STAMP_VARIANT == 1
    .asciz "Mar 19 1997 17:31:18"
.elseif BUILD_STAMP_VARIANT == 2
    .asciz "Sep 24 1996 23:10:30"
.else
    .error "invalid build stamp release"
.endif
ps_module_end:
