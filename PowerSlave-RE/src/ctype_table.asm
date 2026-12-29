; /****************************************************************************
; *
; *                            Open Watcom Project
; *
; *    Portions Copyright (c) 1983-2002 Sybase, Inc. All Rights Reserved.
; *
; *  ========================================================================
; *
; *    This file contains Original Code and/or Modifications of Original
; *    Code as defined in and that are subject to the Sybase Open Watcom
; *    Public License version 1.0 (the 'License'). You may not use this file
; *    except in compliance with the License. BY USING THIS FILE YOU AGREE TO
; *    ALL TERMS AND CONDITIONS OF THE LICENSE. A copy of the License is
; *    provided with the Original Code and Modifications, and is also
; *    available at www.sybase.com/developer/opensource.
; *
; *    The Original Code and all software distributed under the License are
; *    distributed on an 'AS IS' basis, WITHOUT WARRANTY OF ANY KIND, EITHER
; *    EXPRESS OR IMPLIED, AND SYBASE AND ALL CONTRIBUTORS HEREBY DISCLAIM
; *    ALL SUCH WARRANTIES, INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF
; *    MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, QUIET ENJOYMENT OR
; *    NON-INFRINGEMENT. Please see the License for the specific language
; *    governing rights and limitations under the License.
; *
; *  ========================================================================
; *
; * Description:  Character classification table.
; *
; ****************************************************************************/
; Classification rules retain the original Watcom masks and record widths.
; PowerSlave-RE modifications (2026-11-24): symbolic NASM ranges and exact DOS alignment.
bits 32
org CODE_ORG

_CNTRL equ 0x01
_SPACE equ 0x02
_PUNCT equ 0x04
_PRINT equ 0x08
_XDIGT equ 0x10
_DIGIT equ 0x20
_UPPER equ 0x40
_LOWER equ 0x80

__IsTable:
    db 0 ; EOF
    times 9 db _CNTRL ; 0x00 through 0x08
    times 5 db _CNTRL | _SPACE ; 0x09 through 0x0d
    times 18 db _CNTRL ; 0x0e through 0x1f
    db _SPACE | _PRINT ; 0x20
    times 15 db _PUNCT | _PRINT ; 0x21 through 0x2f
    times 10 db _PRINT | _XDIGT | _DIGIT ; 0x30 through 0x39
    times 7 db _PUNCT | _PRINT ; 0x3a through 0x40
    times 6 db _PRINT | _XDIGT | _UPPER ; 0x41 through 0x46
    times 20 db _PRINT | _UPPER ; 0x47 through 0x5a
    times 6 db _PUNCT | _PRINT ; 0x5b through 0x60
    times 6 db _PRINT | _XDIGT | _LOWER ; 0x61 through 0x66
    times 20 db _PRINT | _LOWER ; 0x67 through 0x7a
    times 4 db _PUNCT | _PRINT ; 0x7b through 0x7e
    db _CNTRL ; 0x7f
    times 128 db 0 ; 0x80 through 0xff
__IsTable_end:
    times ((-(CODE_ORG + ($ - $$))) & 3) db 0
