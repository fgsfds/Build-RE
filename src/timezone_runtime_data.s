# Reconstructed 2026-11-24 from the original Watcom timezone data and DOS consumers.
# Declaration comparison (c) 2002-2025 The Open Watcom Contributors.
# Portions copyright (c) 1983-2002 Sybase, Inc.
# See licenses/SYBASE-OPEN-WATCOM.txt and the accompanying notice.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
___start_dst:
    .long 0  # tm_sec
    .long 0  # tm_min
    .long 2  # tm_hour
    .long 1  # tm_mday
    .long 3  # tm_mon
    .long 0  # tm_year
    .long 0  # tm_wday
    .long 0  # tm_yday
    .long 0  # tm_isdst
___end_dst:
    .long 0  # tm_sec
    .long 0  # tm_min
    .long TZ_END_HOUR  # tm_hour
    .long 5  # tm_mday
    .long 9  # tm_mon
    .long 0  # tm_year
    .long 0  # tm_wday
    .long 0  # tm_yday
    .long 0  # tm_isdst
_timezone:
    .long 5 * 60 * 60  # Seconds west of GMT.
___dst_adjust:
    .long 60 * 60  # Daylight adjustment in seconds.
_daylight:
    .long 1  # Daylight-saving rules enabled.
.equ DOS_TZ_NAME_CAPACITY, 31
_stzone:
    .asciz "EST"
    .zero DOS_TZ_NAME_CAPACITY - (. - _stzone)
_dtzone:
    .asciz "EDT"
    .zero DOS_TZ_NAME_CAPACITY - (. - _dtzone)
_tzname:
    .long CODE_ORG + (_stzone - ps_module_start)
    .long CODE_ORG + (_dtzone - ps_module_start)
.if TZ_HAS_FLAG
_tzFlag:
    .long 1 << 0  # cache_OS_TZ set, have_OS_TZ clear.
.endif
ps_module_end:
