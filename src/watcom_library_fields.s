# PowerSlave-RE modifications (2026-11-24): typed historical DOS fields and GNU syntax.
#*****************************************************************************
#*
#*                            Open Watcom Project
#*
#* Copyright (c) 2002-2025 The Open Watcom Contributors. All Rights Reserved.
#* Copyright (c) 2002-2021 The Open Watcom Contributors. All Rights Reserved.
#* Copyright (c) 2025-2026 The Open Watcom Contributors. All Rights Reserved.
#* Copyright (c) 2017-2025 The Open Watcom Contributors. All Rights Reserved.
#*    Portions Copyright (c) 1983-2002 Sybase, Inc. All Rights Reserved.
#*
#*  ========================================================================
#*
#*    This file contains Original Code and/or Modifications of Original
#*    Code as defined in and that are subject to the Sybase Open Watcom
#*    Public License version 1.0 (the 'License'). You may not use this file
#*    except in compliance with the License. BY USING THIS FILE YOU AGREE TO
#*    ALL TERMS AND CONDITIONS OF THE LICENSE. A copy of the License is
#*    provided with the Original Code and Modifications, and is also
#*    available at www.sybase.com/developer/opensource.
#*
#*    The Original Code and all software distributed under the License are
#*    distributed on an 'AS IS' basis, WITHOUT WARRANTY OF ANY KIND, EITHER
#*    EXPRESS OR IMPLIED, AND SYBASE AND ALL CONTRIBUTORS HEREBY DISCLAIM
#*    ALL SUCH WARRANTIES, INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF
#*    MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, QUIET ENJOYMENT OR
#*    NON-INFRINGEMENT. Please see the License for the specific language
#*    governing rights and limitations under the License.
#*
# See licenses/SYBASE-OPEN-WATCOM.txt.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.set DOS_ERRNO_SUCCESS, 0
.set DOS_ERRNO_UNKNOWN, -1
.set DOS_ERRNO_ENOENT, 1
.set DOS_ERRNO_E2BIG, 2
.set DOS_ERRNO_ENOEXEC, 3
.set DOS_ERRNO_EBADF, 4
.set DOS_ERRNO_ENOMEM, 5
.set DOS_ERRNO_EACCES, 6
.set DOS_ERRNO_EEXIST, 7
.set DOS_ERRNO_EXDEV, 8
.set DOS_ERRNO_EINVAL, 9
.set DOS_ERRNO_EMFILE, 11
.if WATCOM_LIBRARY_FIELD_GROUP == 0
# environ _DATA.
# environment vector pointer.
_environ:
    .long 0
# per-variable environment flags pointer.
___env_mask:
    .long 0
.elseif WATCOM_LIBRARY_FIELD_GROUP == 1
# argcv386 _DATA.
# argument count.
__argc:
    .long 0
# argument vector pointer.
__argv:
    .long 0
.elseif WATCOM_LIBRARY_FIELD_GROUP == 2
# cstrt386 _NULL.
# three sentinel bytes followed by a zero.
__nullarea:
    .byte 1, 1, 1, 0
.elseif WATCOM_LIBRARY_FIELD_GROUP == 3
# cstrt386 _DATA.
# Intel DOS extender GDA pointer.
__GDAptr:
    .long 0
# DOS/4G information segment.
__D16Infoseg:
    .word 32
# X-32VM zero-based selector.
__x386_zero_base_selector:
    .word 0
.elseif WATCOM_LIBRARY_FIELD_GROUP == 4
# nmalloc _DATA.
# first near mini-heap.
___nheapbeg:
    .long 0
# next mini-heap to search.
___MiniHeapRover:
    .long 0
# cached maximum before the rover.
___LargestSizeB4MiniHeapRover:
    .long 0
.elseif WATCOM_LIBRARY_FIELD_GROUP == 5
# heapen _DATA.
# heap growth enabled.
___heap_enabled:
    .long 1
.elseif WATCOM_LIBRARY_FIELD_GROUP == 6
# amblksiz _DATA.
# initial heap allocation block size.
__amblksiz:
    .long 16
.elseif WATCOM_LIBRARY_FIELD_GROUP == 7
# exit _DATA.
# atexit dispatcher.
___atexit:
    .long _null_exit_rtn_
# INT 23 shutdown handler.
___int23_exit:
    .long __null_int23_exit_
# FPE shutdown handler.
___FPE_handler_exit:
    .long _null_exit_rtn_
.elseif WATCOM_LIBRARY_FIELD_GROUP == 8
# dosret _DATA.
# DOS error to Watcom errno translation.
_xlat:
    .byte DOS_ERRNO_SUCCESS  #  0 no error
    .byte DOS_ERRNO_EINVAL  #  1 invalid function
    .byte DOS_ERRNO_ENOENT  #  2 file not found
    .byte DOS_ERRNO_ENOENT  #  3 path not found
    .byte DOS_ERRNO_EMFILE  #  4 no handles left
    .byte DOS_ERRNO_EACCES  #  5 access denied
    .byte DOS_ERRNO_EBADF  #  6 invalid handle
    .byte DOS_ERRNO_ENOMEM  #  7 memory control blocks destroyed
    .byte DOS_ERRNO_ENOMEM  #  8 insufficient memory
    .byte DOS_ERRNO_ENOMEM  #  9 invalid memory block
    .byte DOS_ERRNO_E2BIG  # 10 invalid environment
    .byte DOS_ERRNO_ENOEXEC  # 11 invalid format
    .byte DOS_ERRNO_UNKNOWN  # 12 invalid access code
    .byte DOS_ERRNO_UNKNOWN  # 13 invalid data
    .byte DOS_ERRNO_EEXIST  # 14 file exists
    .byte DOS_ERRNO_EXDEV  # 15 invalid drive
    .byte DOS_ERRNO_EACCES  # 16 remove current directory
    .byte DOS_ERRNO_EXDEV  # 17 different device
    .byte DOS_ERRNO_ENOENT  # 18 no more files
    .byte DOS_ERRNO_UNKNOWN  # 19 unknown error
.else
    .error "Unknown Watcom library field group"
.endif
ps_module_end:
