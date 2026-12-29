; Both publics share the register restore at the end of the first routine.
%include "allocate_runtime_region.asm"
%define ALLOCATE_RUNTIME_REGION_EPILOGUE allocate_runtime_region.done
%include "adjust_program_break.asm"
