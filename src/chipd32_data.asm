;*****************************************************************************
;*
;*                            Open Watcom Project
;*
;*    Portions Copyright (c) 1983-2002 Sybase, Inc. All Rights Reserved.
;*
;*  ========================================================================
;*
;*    This file contains Original Code and/or Modifications of Original
;*    Code as defined in and that are subject to the Sybase Open Watcom
;*    Public License version 1.0 (the 'License'). You may not use this file
;*    except in compliance with the License. BY USING THIS FILE YOU AGREE TO
;*    ALL TERMS AND CONDITIONS OF THE LICENSE. A copy of the License is
;*    provided with the Original Code and Modifications, and is also
;*    available at www.sybase.com/developer/opensource.
;*
;*    The Original Code and all software distributed under the License are
;*    distributed on an 'AS IS' basis, WITHOUT WARRANTY OF ANY KIND, EITHER
;*    EXPRESS OR IMPLIED, AND SYBASE AND ALL CONTRIBUTORS HEREBY DISCLAIM
;*    ALL SUCH WARRANTIES, INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF
;*    MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, QUIET ENJOYMENT OR
;*    NON-INFRINGEMENT. Please see the License for the specific language
;*    governing rights and limitations under the License.
;*
;*  ========================================================================
;*
;* Description:  WHEN YOU FIGURE OUT WHAT THIS FILE DOES, PLEASE
;*               DESCRIBE IT HERE!
;*
;*****************************************************************************
;
;
; static char sccs_id[] = "@(#)patch32.asm      1.12  12/21/94  14:53:51";
;
; This code is being published by Intel to users of the Pentium(tm)
; processor.  Recipients are authorized to copy, modify, compile, use and
; distribute the code.
;
; Intel makes no warranty of any kind with regard to this code, including
; but not limited to, implied warranties or merchantability and fitness for
; a particular purpose. Intel assumes no responsibility for any errors that
; may appear in this code.
;
; No patent licenses are granted, express or implied.
;
;
; PowerSlave-RE modifications (2026-11-24): GNU syntax and retail bindings.
; 64 external object-3 dispatch pointers select instruction entries in this bank.
; Reconstructed chipd32 module; preserves original register and stack calling sequences.
; NASM data declarations, based on the pinned upstream chipd32.asm.
bits 32
org CODE_ORG
fdiv_risc_table:
%assign risk_index 0
%rep 16
    db risk_index * ((risk_index % 3) = 1)
    %assign risk_index risk_index + 1
%endrep
fdiv_scale_1: dd 0.9375
fdiv_scale_2: dd 1.0625
one_shl_63: dd 9223372036854775808.0
dispatch_table:
    dd fdiv_case_0
    dd fdiv_case_1
    dd fdiv_case_2
    dd fdiv_case_3
    dd fdiv_case_4
    dd fdiv_case_5
    dd fdiv_case_6
    dd fdiv_case_7
    dd fdiv_case_8
    dd fdiv_case_9
    dd fdiv_case_10
    dd fdiv_case_11
    dd fdiv_case_12
    dd fdiv_case_13
    dd fdiv_case_14
    dd fdiv_case_15
    dd fdiv_case_16
    dd fdiv_case_17
    dd fdiv_case_18
    dd fdiv_case_19
    dd fdiv_case_20
    dd fdiv_case_21
    dd fdiv_case_22
    dd fdiv_case_23
    dd fdiv_case_24
    dd fdiv_case_25
    dd fdiv_case_26
    dd fdiv_case_27
    dd fdiv_case_28
    dd fdiv_case_29
    dd fdiv_case_30
    dd fdiv_case_31
    dd fdiv_case_32
    dd fdiv_case_33
    dd fdiv_case_34
    dd fdiv_case_35
    dd fdiv_case_36
    dd fdiv_case_37
    dd fdiv_case_38
    dd fdiv_case_39
    dd fdiv_case_40
    dd fdiv_case_41
    dd fdiv_case_42
    dd fdiv_case_43
    dd fdiv_case_44
    dd fdiv_case_45
    dd fdiv_case_46
    dd fdiv_case_47
    dd fdiv_case_48
    dd fdiv_case_49
    dd fdiv_case_50
    dd fdiv_case_51
    dd fdiv_case_52
    dd fdiv_case_53
    dd fdiv_case_54
    dd fdiv_case_55
    dd fdiv_case_56
    dd fdiv_case_57
    dd fdiv_case_58
    dd fdiv_case_59
    dd fdiv_case_60
    dd fdiv_case_61
    dd fdiv_case_62
%if (fdiv_case_63 >> 24) != 0
    %error Terminal dispatch offset does not fit three stored bytes
%endif
    dw fdiv_case_63 & 0xffff
    db (fdiv_case_63 >> 16) & 0xff
