# PowerSlave-RE modifications (2026-11-24): typed DOS layout and GNU syntax.
#****************************************************************************
#
#                            Open Watcom Project
#
# Copyright (c) 2002-2023 The Open Watcom Contributors. All Rights Reserved.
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
# See licenses/SYBASE-OPEN-WATCOM.txt and the original source pins.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if WATCOM_MATH_GROUP == 0
infinity_text:
    .asciz "inf"
nan_text:
    .asciz "nan"
.elseif WATCOM_MATH_GROUP == 1
floor_negative_fraction_adjustment:
    .double -1.0
.elseif WATCOM_MATH_GROUP == 2
fdiv_tolerance:
    .double 1.0e-8
.elseif WATCOM_MATH_GROUP == 3
leading_zero_lower_bound:
    .double -1.0
.elseif WATCOM_MATH_GROUP == 4
math_function_acos:
    .asciz "acos"
math_function_asin:
    .asciz "asin"
math_function_sqrt:
    .asciz "sqrt"
math_function_exp:
    .asciz "exp"
math_function_cosh:
    .asciz "cosh"
math_function_sinh:
    .asciz "sinh"
math_function_pow:
    .asciz "pow"
math_function_acosh:
    .asciz "acosh"
math_function_log2:
    .asciz "log2"
math_function_log:
    .asciz "log"
math_function_log10:
    .asciz "log10"
math_function_atanh:
    .asciz "atanh"
math_function_atan2:
    .asciz "atan2"
math_function_ipow:
    .asciz "ipow"
math_function_dpowi:
    .asciz "dpowi"
math_function_cos:
    .asciz "cos"
math_function_sin:
    .asciz "sin"
math_function_tan:
    .asciz "tan"
math_function_y0:
    .asciz "y0"
math_function_y1:
    .asciz "y1"
math_function_yn:
    .asciz "yn"
math_function_mod:
    .asciz "mod"
math_function_cotan:
    .asciz "cotan"
.elseif WATCOM_MATH_GROUP == 5
.set math_function_acos, MATH_FUNC_TEXT + 0
.set math_function_asin, MATH_FUNC_TEXT + 5
.set math_function_sqrt, MATH_FUNC_TEXT + 10
.set math_function_exp, MATH_FUNC_TEXT + 15
.set math_function_cosh, MATH_FUNC_TEXT + 19
.set math_function_sinh, MATH_FUNC_TEXT + 24
.set math_function_pow, MATH_FUNC_TEXT + 29
.set math_function_acosh, MATH_FUNC_TEXT + 33
.set math_function_log2, MATH_FUNC_TEXT + 39
.set math_function_log, MATH_FUNC_TEXT + 44
.set math_function_log10, MATH_FUNC_TEXT + 48
.set math_function_atanh, MATH_FUNC_TEXT + 54
.set math_function_atan2, MATH_FUNC_TEXT + 60
.set math_function_ipow, MATH_FUNC_TEXT + 66
.set math_function_dpowi, MATH_FUNC_TEXT + 71
.set math_function_cos, MATH_FUNC_TEXT + 77
.set math_function_sin, MATH_FUNC_TEXT + 81
.set math_function_tan, MATH_FUNC_TEXT + 85
.set math_function_y0, MATH_FUNC_TEXT + 89
.set math_function_y1, MATH_FUNC_TEXT + 92
.set math_function_yn, MATH_FUNC_TEXT + 95
.set math_function_mod, MATH_FUNC_TEXT + 98
.set math_function_cotan, MATH_FUNC_TEXT + 102
_MathFuncNames:
    .long math_function_acos
    .long math_function_asin
    .long math_function_sqrt
    .long math_function_exp
    .long math_function_cosh
    .long math_function_sinh
    .long math_function_pow
    .long math_function_acosh
    .long math_function_log2
    .long math_function_log
    .long math_function_log10
    .long math_function_atanh
    .long math_function_atan2
    .long math_function_ipow
    .long math_function_dpowi
    .long math_function_cos
    .long math_function_sin
    .long math_function_tan
    .long math_function_y0
    .long math_function_y1
    .long math_function_yn
    .long math_function_mod
    .long math_function_cotan
.elseif WATCOM_MATH_GROUP == 6
math_error_domain:
    .asciz "Domain error"
math_error_singularity:
    .asciz "Argument singularity"
math_error_overflow:
    .asciz "Overflow range error"
math_error_underflow:
    .asciz "Underflow range error"
math_error_total_loss:
    .asciz "Total loss of significance"
math_error_partial_loss:
    .asciz "Partial loss of significance"
.elseif WATCOM_MATH_GROUP == 7
.set math_error_domain, MATH_ERROR_TEXT + 0
.set math_error_singularity, MATH_ERROR_TEXT + 13
.set math_error_overflow, MATH_ERROR_TEXT + 34
.set math_error_underflow, MATH_ERROR_TEXT + 55
.set math_error_total_loss, MATH_ERROR_TEXT + 77
.set math_error_partial_loss, MATH_ERROR_TEXT + 104
_Msgs:
    .long 0
    .long math_error_domain
    .long math_error_singularity
    .long math_error_overflow
    .long math_error_underflow
    .long math_error_total_loss
    .long math_error_partial_loss
.elseif WATCOM_MATH_GROUP == 8
__RWD_matherr:
    .long __matherr
.elseif WATCOM_MATH_GROUP == 9
    .zero ((-CODE_ORG) & 3)
.else
    .error "Unknown Watcom math runtime group"
.endif
ps_module_end:
