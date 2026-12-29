# PowerSlave-RE modifications (2026-11-24): typed original DOS scalars and GNU syntax.
#****************************************************************************
#
#                            Open Watcom Project
#
#    Portions Copyright (c) 1983-2002 Sybase, Inc. All Rights Reserved.
#
#  ========================================================================
#
#    This file contains Original Code and/or Modifications of Original
#    Code as defined in and that are subject to the Sybase Open Watcom
#    Public License version 1.0 (the 'License'). You may not use this file
#    except in compliance with the License. BY USING THIS FILE YOU AGREE TO
#    ALL TERMS AND CONDITIONS OF THE LICENSE. A copy of the License is
#    provided with the Original Code and Modifications, and is also
#    available at www.sybase.com/developer/opensource.
#
#    The Original Code and all software distributed under the License are
#    distributed on an 'AS IS' basis, WITHOUT WARRANTY OF ANY KIND, EITHER
#    EXPRESS OR IMPLIED, AND SYBASE AND ALL CONTRIBUTORS HEREBY DISCLAIM
#    ALL SUCH WARRANTIES, INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF
#    MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, QUIET ENJOYMENT OR
#    NON-INFRINGEMENT. Please see the License for the specific language
#    governing rights and limitations under the License.
#
#  ========================================================================
# The Open Watcom Contributors copyright years:
# _8087386.asm and nexttok.h: 2025
# strtok.c: 2015-2025
# rand.c: 2017-2022
# randnext.h and enterdb.c: 2002-2025
# enterdb.h and abort.c: 2002-2022
# See docs/RUNTIME-SCALARS-NOTICE.txt and licenses/SYBASE-OPEN-WATCOM.txt.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if WATCOM_FINAL_SCALAR_GROUP == 0
# _8087386.
# hardware or emulated x87 presence.
__8087:
    .byte 0
# hardware x87 presence.
__real87:
    .byte 0
# Following DWORD-aligned member: strerror.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
.elseif WATCOM_FINAL_SCALAR_GROUP == 1
# strtok.
# saved strtok cursor.
_nexttok:
    .long 0
.elseif WATCOM_FINAL_SCALAR_GROUP == 2
# rand.
# rand internal state.
_next:
    .long 1
.elseif WATCOM_FINAL_SCALAR_GROUP == 3
# umaskval.
# file-permission creation mask.
___umaskval:
    .long 0
.elseif WATCOM_FINAL_SCALAR_GROUP == 4
# enterdb.
# volatile debugger-present flag.
___WD_Present:
    .byte 0
# Following DWORD-aligned member: ftos.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
.elseif WATCOM_FINAL_SCALAR_GROUP == 5
# abort.
# abort callback.
___abort:
    .long __terminate_
.else
    .error "Unknown Watcom runtime scalar group"
.endif
ps_module_end:
