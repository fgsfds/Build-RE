# PowerSlave-RE modifications (2026-11-24): typed generators and exact rational extended-real validation.
#*****************************************************************************
#*
#*                            Open Watcom Project
#*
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
#*  ========================================================================
"""Typed Watcom emulator tables, independent of game executables.

Polynomial decimal literals: Open Watcom fpuemu, commit
 ea9d6d3f47b163555dc12174dd367316c18a168b (386atan/log/sind/f2xm1.inc).
See licenses/SYBASE-OPEN-WATCOM.txt and docs/EMU387-PROVENANCE.md.
"""
from fractions import Fraction
from struct import pack

COEFFICIENTS = {
    # 386atan.inc
    'atan': (
        '0.0443895157187',
        '-0.06483193510303',
        '0.0767936869066',
        '-0.0909037114191074',
        '0.11111097898051048',
        '-0.14285714102825545',
        '0.1999999999872945',
        '-0.3333333333332993',
        '1.0',
    ),
    # 386log.inc
    'log': (
        '-0.78956112887491257267',
        '0.16383943563021534222e+2',
        '-0.64124943423745581147e+2',
        '1.0',
        '-0.35667977739034646171e+2',
        '0.31203222091924532844e+3',
        '-0.76949932108494879777e+3',
    ),
    # 386sind.inc
    'sincos': (
        '0.0000000000000028114572543455207631',
        '-0.00000000000076471637318198164759',
        '0.00000000016059043836821614599',
        '-0.000000025052108385441718775',
        '0.0000027557319223985890652',
        '-0.00019841269841269841269',
        '0.0083333333333333333333',
        '-0.16666666666666666666',
        '1.00000000000000000000',
        '0.000000000000047794773323873852974',
        '-0.000000000011470745597729724713',
        '0.0000000020876756987868098979',
        '-0.00000027557319223985890652',
        '0.000024801587301587301587',
        '-0.0013888888888888888888',
        '0.041666666666666666666',
        '-0.50000000000000000000',
        '1.00000000000000000000',
    ),
    # 386f2xm1.inc
    'exponential': (
        '1.0442737824274138403',
        '1.0905077326652576592',
        '1.1892071150027210667',
        '1.4142135623730950488',
    ),
}


def extended80(decimal):
    """Encode zero or a normal decimal real, rounding nearest, ties to even."""
    value = Fraction(decimal)
    sign = int(value < 0)
    value = abs(value)
    if not value:
        return bytes(10)
    exponent = value.numerator.bit_length() - value.denominator.bit_length()
    if value < Fraction(2) ** exponent:
        exponent -= 1
    scaled = value * Fraction(2) ** (63 - exponent)
    mantissa, remainder = divmod(scaled.numerator, scaled.denominator)
    mantissa += int(2 * remainder > scaled.denominator or
                    (2 * remainder == scaled.denominator and mantissa & 1))
    if mantissa == 2 ** 64:
        mantissa >>= 1
        exponent += 1
    if not -16382 <= exponent <= 16383:
        raise ValueError("Only normal extended reals are supported")
    return pack("<QH", mantissa, sign << 15 | exponent + 16383)


def layout_bytes(name):
    if name in COEFFICIENTS:
        return b"".join(extended80(value) for value in COEFFICIENTS[name])
    if name == "prefix":
        stack = b"".join(pack("<5H",10*((i+1)%8),10*((i-1)%8),i<<11,i,0) for i in range(8))
        tags = b"".join(pack("<5H",0xffff ^ (3<<(2*i)),1<<(2*i),0,2<<(2*i),3<<(2*i)) for i in range(8))
        conditions = bytes((1,64,0,1|4|64))
        quotient = bytes(((i&4)>>2)|((i&2)<<5)|((i&1)<<1) for i in range(8))
        return extended80("0") + stack + tags + conditions + quotient
    if name == "masks":
        return pack("<32I", *(0x7fffffff >> bit for bit in range(32)))
    if name == "degree":
        return pack("<9H",0,1,2,3,4,4,5,5,6)
    raise ValueError("Unknown emulator data layout")
