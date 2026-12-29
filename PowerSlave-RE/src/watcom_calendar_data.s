# Reconstructed 2026-11-24 from Watcom calendar declarations and DOS consumers.
# See docs/CALENDAR-WATCOM-NOTICE.txt and licenses/SYBASE-OPEN-WATCOM.txt.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if CALENDAR_DATA_GROUP == 0
asctime_months:
    .ascii "JFMAMJJASOND"  # Character position 1.
    .ascii "aeapauuuecoe"  # Character position 2.
    .ascii "nbrrynlgptvc"  # Character position 3.
asctime_weekdays:
    .ascii "SMTWTFS"  # Character position 1.
    .ascii "uouehra"  # Character position 2.
    .ascii "nneduit"  # Character position 3.
.endif

.if CALENDAR_DATA_GROUP == 1
___diyr:
    .set elapsed_days, 0
    .word elapsed_days  # Days before Jan.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Feb.
    .set elapsed_days, elapsed_days + 28
    .word elapsed_days  # Days before Mar.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Apr.
    .set elapsed_days, elapsed_days + 30
    .word elapsed_days  # Days before May.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Jun.
    .set elapsed_days, elapsed_days + 30
    .word elapsed_days  # Days before Jul.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Aug.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Sep.
    .set elapsed_days, elapsed_days + 30
    .word elapsed_days  # Days before Oct.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Nov.
    .set elapsed_days, elapsed_days + 30
    .word elapsed_days  # Days before Dec.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days in the whole year.
___dilyr:
    .set elapsed_days, 0
    .word elapsed_days  # Days before Jan.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Feb.
    .set elapsed_days, elapsed_days + 29
    .word elapsed_days  # Days before Mar.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Apr.
    .set elapsed_days, elapsed_days + 30
    .word elapsed_days  # Days before May.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Jun.
    .set elapsed_days, elapsed_days + 30
    .word elapsed_days  # Days before Jul.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Aug.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Sep.
    .set elapsed_days, elapsed_days + 30
    .word elapsed_days  # Days before Oct.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days before Nov.
    .set elapsed_days, elapsed_days + 30
    .word elapsed_days  # Days before Dec.
    .set elapsed_days, elapsed_days + 31
    .word elapsed_days  # Days in the whole year.
.endif
ps_module_end:
