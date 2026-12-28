extern void save_source(const void *);
#pragma aux save_source = parm [esi] modify exact [];
extern void save_count(unsigned);
#pragma aux save_count = parm [ecx] modify exact [];
extern const unsigned char *move_source(void);
#pragma aux move_source = value [esi] modify exact [];
extern unsigned move_count(void);
#pragma aux move_count = value [ecx] modify exact [];
extern void *move_destination(void);
#pragma aux move_destination = value [eax] modify exact [];
/* Before the overlap test, EDX holds the incoming source. It then holds its end. */
extern const unsigned char *source_or_end_in_edx(void);
#pragma aux source_or_end_in_edx = value [edx] modify exact [];
extern const unsigned char *pointer_in_edx(const unsigned char *);
#pragma aux pointer_in_edx = parm [edx] value [edx] modify exact [];
extern unsigned char *destination_in_edi(unsigned char *);
#pragma aux destination_in_edi = parm [edi] value [edi] modify exact [];
extern const unsigned char *source_in_esi(const unsigned char *);
#pragma aux source_in_esi = parm [esi] value [esi] modify exact [];

/* Both directions widen the near destination to DX:EDI. Save ES before
 * passing that same far pointer in ES:EDI for the string instructions.
 * Each path restores the incoming selector after its final byte copy. */
extern unsigned char __far *save_copy_segment(unsigned char __far *destination,
                                               const unsigned char *source, unsigned count);
#pragma aux save_copy_segment = "push es" parm [dx edi] [esi] [ecx] value [dx edi] modify exact [edx];
extern void begin_backward_copy(unsigned char __far *);
#pragma aux begin_backward_copy = "std" parm [es edi] modify exact [es];
extern const unsigned char *backward_source(void);
#pragma aux backward_source = value [esi] modify exact [];
extern unsigned char *backward_destination(void);
#pragma aux backward_destination = value [edi] modify exact [];
extern void backward_words(void);
#pragma aux backward_words = 0x66 0xf3 0xa5 modify exact [esi edi ecx];
/* ADC consumes the carry from the preceding count shift across REP MOVSW. */
extern void backward_tail_count(void);
#pragma aux backward_tail_count = "adc ecx,ecx" modify exact [ecx];
extern void backward_bytes(void);
#pragma aux backward_bytes = 0x66 0xf3 0xa4 "pop es" "cld" modify exact [esi edi ecx];
extern void begin_forward_copy(unsigned char __far *);
#pragma aux begin_forward_copy = "push ecx" parm [es edi] modify exact [es];
extern void copy_forward_dwords(void);
#pragma aux copy_forward_dwords = "rep movsd" modify exact [esi edi ecx];
extern void restore_forward_count(void);
#pragma aux restore_forward_count = "pop ecx" modify exact [ecx];
extern void finish_forward_copy(void);
#pragma aux finish_forward_copy = "rep movsb" "pop es" modify exact [esi edi ecx];

void *memmove(void *, const void *, unsigned);
#pragma aux memmove modify exact [eax edx ebx es];
void *memmove(void *destination, const void *source, unsigned count)
{
    const unsigned char *end, *from, *to;

    save_source(source);
    save_count(count);
    from = source_or_end_in_edx();
    to = move_destination();
    if (from == to)
        goto done;
    if ((unsigned long)from < (unsigned long)to) {
        end = pointer_in_edx(source_or_end_in_edx() + count);
        if ((unsigned long)end > (unsigned long)move_destination()) {
            unsigned char *last = destination_in_edi((unsigned char *)move_destination() + move_count());
            const unsigned char *last_source = source_in_esi(source_or_end_in_edx() - 1);
            --last;
            begin_backward_copy(save_copy_segment(last, last_source, move_count()));
            source_in_esi(backward_source() - 1);
            destination_in_edi(backward_destination() - 1);
            save_count(move_count() >> 1);
            backward_words();
            backward_tail_count();
            source_in_esi(backward_source() + 1);
            destination_in_edi(backward_destination() + 1);
            backward_bytes();
            return move_destination();
        }
    }
    begin_forward_copy(save_copy_segment(move_destination(), move_source(),
                                         move_count()));
    save_count(move_count() >> 2);
    copy_forward_dwords();
    restore_forward_count();
    save_count(move_count() & 3);
    finish_forward_copy();
done:
    return move_destination();
}
