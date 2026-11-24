# Symbolic default allocation callbacks and status version-text pointer.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if DLL_VERSION_POINTER_FIELD == 0
_MEM_alloc:
    .long malloc_
.elseif DLL_VERSION_POINTER_FIELD == 1
_MEM_free:
    .long free_
.elseif DLL_VERSION_POINTER_FIELD == 2
_versionstr:
    .long VERSION_BUILD_STAMP
.else
    .error "invalid DLL/version pointer field"
.endif
ps_module_end:
