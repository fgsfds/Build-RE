/* Watcom DOS printf engine. The nine helpers are private to this member.
   The parser stores precision in length. Conversion replaces it with the
   output length before the driver applies padding and calls the writer.

   Empty Watcom aux bodies describe register inputs, results and scratch
   registers. The compiler emits the instructions, including the segmented
   pointer loads, argument traversal and stack frames. */

typedef struct {
    void *destination;
    int width, length, precision_zeroes;
    unsigned count;
    unsigned char flags, type, pad;
    char prefix[5];
} FormatState;

typedef void FormatWriter(FormatState *, unsigned);
#pragma aux FormatWriter parm [eax] [edx] modify exact [eax ecx edx];
typedef FormatWriter *PutCharacter;

typedef struct {
    const char *volatile null_text;
    volatile unsigned numeric;
} ConversionFrame;

static const char *getprintspecs(const char *, const int **, FormatState *);
#pragma aux getprintspecs modify exact [eax ebx edx];
static void *formstring(char *, void *, FormatState *, const char *);
#pragma aux formstring parm caller [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx];
static const char *evalflags(const char *, FormatState *);
static void zupstr(unsigned char *);
#pragma aux zupstr modify exact [eax];

/* Keep the C output and argument operations in the original register ABI. */
extern int value_in_eax(int);
#pragma aux value_in_eax = "" parm [eax] value [eax] modify exact [];
extern int value_in_edx(int);
#pragma aux value_in_edx = "" parm [edx] value [edx] modify exact [];
extern int value_in_ecx(int);
#pragma aux value_in_ecx = "" parm [ecx] value [ecx] modify exact [];
extern FormatState *writer_state(FormatState *);
#pragma aux writer_state = "" parm [eax] value [eax] modify exact [edx];
extern unsigned char byte_in_cl(unsigned char);
#pragma aux byte_in_cl = "" parm [cl] value [cl] modify exact [];
extern unsigned char byte_in_bl(unsigned char);
#pragma aux byte_in_bl = "" parm [bl] value [bl] modify exact [];
extern unsigned char byte_in_al(unsigned char);
#pragma aux byte_in_al = "" parm [al] value [al] modify exact [];
extern unsigned char byte_in_dh(unsigned char);
#pragma aux byte_in_dh = "" parm [dh] value [dh] modify exact [];
extern const char *pattern_in_edi(void);
#pragma aux pattern_in_edi = "" value [edi] modify exact [];
extern const char *pattern_in_eax(const char *);
#pragma aux pattern_in_eax = "" parm [eax] value [eax] modify exact [];
extern unsigned value_cursor(void);
#pragma aux value_cursor = "" value [ebx] modify exact [];
extern void value_cursor_in_ebx(unsigned);
#pragma aux value_cursor_in_ebx = "" parm [ebx] modify exact [];
extern const unsigned char *prefix_in_ecx(const unsigned char *);
#pragma aux prefix_in_ecx = "" parm [ecx] value [ecx] modify exact [];
extern const unsigned char *prefix_position(void);
#pragma aux prefix_position = "" value [ecx] modify exact [];
extern void *args_in_esi(void);
#pragma aux args_in_esi = "" value [esi] modify exact [];
extern void *args_in_edx(void *);
#pragma aux args_in_edx = "" parm [edx] value [edx] modify exact [];
extern FormatState *state_in_ebx(FormatState *);
#pragma aux state_in_ebx = "" parm [ebx] value [ebx] modify exact [];
extern void *scratch_in_ecx(void *);
#pragma aux scratch_in_ecx = "" parm [ecx] value [ecx] modify exact [];

extern const unsigned char __far *far_value(void);
#pragma aux far_value = value [es ebx] modify exact [];
extern void clear_writer_byte(unsigned long zero);
#pragma aux clear_writer_byte = "" parm [edx] modify exact [];
extern unsigned writer_byte(void);
#pragma aux writer_byte = "" value [edx] modify exact [];
extern void put_writer_byte(unsigned char);
#pragma aux put_writer_byte = "" parm [dl] modify exact [];
extern void pattern_to_edi(const char *);
#pragma aux pattern_to_edi = "" parm [edi] modify exact [];

extern unsigned char **argument_list(void);
#pragma aux argument_list = "" value [esi] modify exact [];
extern unsigned char *count_cursor_eax(unsigned char *);
#pragma aux count_cursor_eax = "" parm [eax] value [eax] modify exact [];
extern unsigned char *count_cursor_ebx(unsigned char *);
#pragma aux count_cursor_ebx = "" parm [ebx] value [ebx] modify exact [];
extern unsigned char *count_cursor_ecx(unsigned char *);
#pragma aux count_cursor_ecx = "" parm [ecx] value [ecx] modify exact [];
extern unsigned char *count_cursor_edx(unsigned char *);
#pragma aux count_cursor_edx = "" parm [edx] value [edx] modify exact [];
extern void count_address_to_edx(unsigned *);
#pragma aux count_address_to_edx = "" parm [edx] modify exact [];

extern void far_count_to_edx(unsigned __far *);
#pragma aux far_count_to_edx = parm [es edx] modify exact [es];
extern unsigned returned_selector(void);
#pragma aux returned_selector = value [edx] modify exact [];
extern void select_value_segment(unsigned);
#pragma aux select_value_segment = parm [es] modify exact [es];
extern unsigned char byte_in_dl(unsigned char);
#pragma aux byte_in_dl = "" parm [dl] value [dl] modify exact [];
extern unsigned converted_address(void);
#pragma aux converted_address = "" value [eax] modify exact [];
extern void *buffer_in_eax(void *);
#pragma aux buffer_in_eax = "" parm [eax] value [eax] modify exact [];
extern void arguments_to_esi(void *);
#pragma aux arguments_to_esi = "" parm [esi] modify exact [];
extern const char *incoming_pattern(void);
#pragma aux incoming_pattern = "" value [edx] modify exact [];
extern unsigned char flag_byte(void);
#pragma aux flag_byte = "" value [bl] modify exact [];
extern const char *next_specifier(void);
#pragma aux next_specifier = value [eax] modify exact [];

/* %n accepts near and far pointers with the original Watcom stack widths. */
extern unsigned *count_pointer(void);
#pragma aux count_pointer = value [edx] modify exact [];
extern unsigned __far *far_count_pointer(void);
#pragma aux far_count_pointer = value [es edx] modify exact [];

/* Output uses the converted value's selector and leaves the callback count in
 * the format state. The state and the temporary text share one stack frame.
 */

typedef struct {
    char buffer[40];
    FormatState state;
    PutCharacter writer;
    char scratch;
} FormatFrame;

/* The four arguments arrive in registers. Keep the word size live
   across conversions for the near and far argument cursors. */
int __prtf(void *, const char *, void *, PutCharacter);
#pragma aux __prtf parm [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx];
int __prtf(void *destination, const char *pattern, void *args, PutCharacter writer)
{
    volatile FormatFrame frame;
    FormatState *state;
    void *buffer, *scratch, *arguments;
    const char *conversion;
    unsigned char ch, flags;
    unsigned count;
    unsigned word_size;

    arguments_to_esi(args);
    frame.writer = writer;
    byte_in_bl(0);
    frame.state.destination = destination;
    frame.scratch = flag_byte();
    frame.state.flags = flag_byte();
    value_cursor_in_ebx(0);
    pattern_to_edi(incoming_pattern());
    frame.state.count = value_cursor();
    word_size = sizeof(unsigned);
    goto scan_format;

parse_conversion:
    state = state_in_ebx((FormatState *)&frame.state);
    arguments = args_in_edx(args_in_esi());
    conversion = getprintspecs(next_specifier(), arguments, state);
    pattern_to_edi(conversion);
    ch = byte_in_al(*(const unsigned char *)conversion);
    pattern_to_edi(pattern_in_edi() + 1);
    frame.state.type = ch;
    if (!ch)
        goto done;
    if (ch != 'n')
        goto format_value;
    flags = byte_in_bl(frame.state.flags);
    if (!(flags & 0x20))
        goto check_short_count;
    if (!(flags & 0x80))
        goto check_near_long_count;
    {
        unsigned char *cursor = count_cursor_ecx(*argument_list());
        cursor = count_cursor_ecx(cursor + 8);
        *argument_list() = cursor;
        far_count_to_edx(*(unsigned __far **)(cursor - 8));
    }
store_far_count:
    *far_count_pointer() = (unsigned)value_in_eax(frame.state.count);
    goto scan_format;

check_near_long_count:
    if (!(flags & 0x40))
        goto store_near_long_count;
    {
        unsigned char *cursor = count_cursor_ebx(*argument_list());
        cursor = count_cursor_ebx(cursor + word_size);
        *argument_list() = cursor;
        count_address_to_edx(*(unsigned **)(cursor - 4));
    }
store_count:
    count = (unsigned)value_in_eax(frame.state.count);
    *count_pointer() = count;
scan_format:
    ch = byte_in_cl(*pattern_in_edi());
    if (!ch)
        goto done;
    pattern_in_eax(pattern_in_edi() + 1);
    if (ch == '%')
        goto parse_conversion;
    pattern_to_edi(next_specifier());
    clear_writer_byte(0);
    state = writer_state((FormatState *)&frame.state);
    put_writer_byte(ch);
    frame.writer(state, writer_byte());
    goto scan_format;

store_near_long_count:
    {
        unsigned char *cursor = count_cursor_edx(*argument_list());
        cursor = count_cursor_edx(cursor + word_size);
        *argument_list() = cursor;
        count_address_to_edx(*(unsigned **)(cursor - 4));
    }
    goto store_count;

check_short_count:
    if (!(flags & 0x10))
        goto check_default_far_count;
    if (!(flags & 0x80))
        goto check_near_short_count;
    {
        unsigned char *cursor = count_cursor_eax(*argument_list());
        cursor = count_cursor_eax(cursor + 8);
        *argument_list() = cursor;
        far_count_to_edx(*(unsigned __far **)(cursor - 8));
    }
    *(unsigned short __far *)far_count_pointer() = (unsigned short)value_in_eax(frame.state.count);
    goto scan_format;

check_near_short_count:
    if (!(flags & 0x40))
        goto read_short_count_pointer;
    {
        unsigned char *cursor = count_cursor_ecx(*argument_list());
        cursor = count_cursor_ecx(cursor + word_size);
        *argument_list() = cursor;
        count_address_to_edx(*(unsigned **)(cursor - 4));
    }
store_short_count:
    count = (unsigned)value_in_eax(frame.state.count);
    *(unsigned short *)count_pointer() = (unsigned short)count;
    goto scan_format;

read_short_count_pointer:
    {
        unsigned char *cursor = count_cursor_ebx(*argument_list());
        cursor = count_cursor_ebx(cursor + word_size);
        *argument_list() = cursor;
        count_address_to_edx(*(unsigned **)(cursor - 4));
    }
    goto store_short_count;

check_default_far_count:
    if (flags & 0x80) {
        {
        unsigned char *cursor = count_cursor_edx(*argument_list());
        cursor = count_cursor_edx(cursor + 8);
        *argument_list() = cursor;
        far_count_to_edx(*(unsigned __far **)(cursor - 8));
    }
        goto store_far_count;
    }
    if (!(flags & 0x40))
        goto read_default_count_pointer;
    {
        unsigned char *cursor = count_cursor_eax(*argument_list());
        cursor = count_cursor_eax(cursor + word_size);
        *argument_list() = cursor;
        count_address_to_edx(*(unsigned **)(cursor - 4));
    }
    goto store_count;

read_default_count_pointer:
    {
        unsigned char *cursor = count_cursor_ecx(*argument_list());
        cursor = count_cursor_ecx(cursor + word_size);
        *argument_list() = cursor;
        count_address_to_edx(*(unsigned **)(cursor - 4));
    }
    goto store_count;

format_value:
    buffer = buffer_in_eax((void *)frame.buffer);
    state = state_in_ebx((FormatState *)&frame.state);
    scratch = scratch_in_ecx((void *)&frame.scratch);
    arguments = args_in_edx(args_in_esi());
    formstring(buffer, arguments, state, scratch);
    select_value_segment(returned_selector());
    flags = byte_in_dl(frame.state.flags);
    value_cursor_in_ebx(converted_address());
    if (!(flags & 8) && frame.state.pad == ' ') {
        for (;;) {
            int width = value_in_eax(frame.state.width - 1);
            frame.state.width = width;
            if (width < 0)
                break;
            clear_writer_byte(0);
            state = writer_state((FormatState *)&frame.state);
            put_writer_byte(frame.state.pad);
            frame.writer(state, writer_byte());
        }
    }
    prefix_in_ecx((const unsigned char *)frame.state.prefix);
    while ((ch = byte_in_al(*prefix_position())) != 0) {
        clear_writer_byte(0);
        put_writer_byte(ch);
        state = writer_state((FormatState *)&frame.state);
        prefix_in_ecx(prefix_position() + 1);
        frame.writer(state, writer_byte());
    }

    for (;;) {
        int remaining = value_in_eax(frame.state.precision_zeroes);
        frame.state.precision_zeroes = value_in_ecx(remaining - 1);
        if (!remaining)
            break;
        frame.writer(writer_state((FormatState *)&frame.state), '0');
    }

    if (!(frame.state.flags & 8) && frame.state.pad != ' ') {
        for (;;) {
            int width = value_in_eax(frame.state.width - 1);
            frame.state.width = width;
            if (width < 0)
                break;
            clear_writer_byte(0);
            state = writer_state((FormatState *)&frame.state);
            put_writer_byte(frame.state.pad);
            frame.writer(state, writer_byte());
        }
    }

    ch = byte_in_dh(frame.state.type);
    if (ch != 's' && ch != 'S')
        goto emit_value;
    if (!(frame.state.flags & 0x20))
        goto emit_string;
    for (;;) {
        int remaining = value_in_eax(frame.state.length);
        frame.state.length = value_in_ecx(remaining - 1);
        if (!remaining)
            break;
        clear_writer_byte(0);
        state = writer_state((FormatState *)&frame.state);
        put_writer_byte(*far_value());
        frame.writer(state, writer_byte());
        value_cursor_in_ebx(value_cursor() + 2);
    }
    goto check_trailing_spaces;

emit_string:
    for (;;) {
        int remaining = value_in_eax(frame.state.length);
        frame.state.length = value_in_edx(remaining - 1);
        if (!remaining)
            break;
        clear_writer_byte(0);
        state = writer_state((FormatState *)&frame.state);
        put_writer_byte(*far_value());
        frame.writer(state, writer_byte());
        value_cursor_in_ebx(value_cursor() + 1);
    }
    goto check_trailing_spaces;

emit_value:
    for (;;) {
        int remaining = value_in_eax(frame.state.length);
        frame.state.length = value_in_ecx(remaining - 1);
        if (!remaining)
            break;
        clear_writer_byte(0);
        state = writer_state((FormatState *)&frame.state);
        put_writer_byte(*far_value());
        frame.writer(state, writer_byte());
        value_cursor_in_ebx(value_cursor() + 1);
    }

check_trailing_spaces:
    if (frame.state.flags & 8 && frame.state.width > 0) {
        for (;;) {
            int remaining = value_in_eax(frame.state.width);
            frame.state.width = value_in_edx(remaining - 1);
            if (!remaining)
                break;
            frame.writer(writer_state((FormatState *)&frame.state), ' ');
        }
    }
    goto scan_format;

done:
    count = (unsigned)value_in_eax(frame.state.count);
    return count;
}

/* Parse printf width, precision, and one DOS length modifier. */

/* Bind the C expressions to the registers shared with the parser entry and exits. */
extern void position_in_eax(const char *);
#pragma aux position_in_eax = "" parm [eax] modify exact [];
extern unsigned char character_in_cl(unsigned char);
#pragma aux character_in_cl = "" parm [cl] value [cl] modify exact [];
extern void position_in_edx(const char *);
#pragma aux position_in_edx = "" parm [edx] modify exact [];
extern int integer_in_ecx(int);
#pragma aux integer_in_ecx = "" parm [ecx] value [ecx] modify exact [];
extern unsigned char spec_flags_in_ch(unsigned char);
#pragma aux spec_flags_in_ch = "" parm [ch] value [ch] modify exact [];
extern const char *modifier_end(void);
#pragma aux modifier_end = "" value [edx] modify exact [];

extern void spec_arguments_to_esi(const int **);
#pragma aux spec_arguments_to_esi = "" parm [esi] modify exact [];
extern void flags_in_edx(FormatState *);
#pragma aux flags_in_edx = "" parm [edx] modify exact [];
extern void preserve_extra_store(FormatState *);
#pragma aux preserve_extra_store = "" parm [ebx] modify exact [edx];
extern FormatState *for_flags(void);
#pragma aux for_flags = value [edx] modify exact [];
extern FormatState *fields(void);
#pragma aux fields = value [ebx] modify exact [];
extern const char *position(void);
#pragma aux position = value [eax] modify exact [];
extern unsigned char preserve_width_character(unsigned char);
#pragma aux preserve_width_character = "" parm [cl] value [cl] modify exact [edx];

extern unsigned char current_modifier(void);
#pragma aux current_modifier = value [cl] modify exact [];
extern const int **argument_cursor(void);
#pragma aux argument_cursor = "" value [esi] modify exact [];
extern const int *arguments_in_edx(const int *);
#pragma aux arguments_in_edx = "" parm [edx] value [edx] modify exact [];
extern int integer_in_edx(int);
#pragma aux integer_in_edx = "" parm [edx] value [edx] modify exact [];

/* Read the full register after a zero and low-byte assignment. */
extern int digit_in_edx(void);
#pragma aux digit_in_edx = value [edx] modify exact [];

extern int width_in_edi(int);
#pragma aux width_in_edi = "" parm [edi] value [edi] modify exact [];
extern unsigned char flags_in_dh(unsigned char);
#pragma aux flags_in_dh = "" parm [dh] value [dh] modify exact [];
extern unsigned char from_dh(void);
#pragma aux from_dh = "" value [dh] modify exact [];

static const char *getprintspecs(const char *format, const int **args, FormatState *spec)
{
    unsigned char ch, flags;
    int value, prefix, digit;

    spec_arguments_to_esi(args);
    fields()->prefix[0] = 0;
    preserve_extra_store(fields());
    flags_in_edx(fields());
    fields()->pad = ' ';
    evalflags(position(), for_flags());

    fields()->width = 0;
    ch = character_in_cl(*position());
    ch = preserve_width_character(ch);
    position_in_edx(position());
    if (ch < '0' || ch > '9')
        goto check_star_width;

    do {
        prefix = integer_in_ecx((int)((unsigned)fields()->width * 10));
        integer_in_edx(0);
        byte_in_dl(*position());
        digit = integer_in_edx(digit_in_edx() - '0');
        value = integer_in_ecx((int)((unsigned)prefix + digit));
        position_in_eax(position() + 1);
        fields()->width = value;
        ch = character_in_cl(*position());
        if (ch < '0')
            goto check_precision;
    } while (ch <= '9');
    goto check_precision;

check_star_width:
    if (*position() == '*') {
        const int *arguments = arguments_in_edx(*argument_cursor());
        arguments = arguments_in_edx(arguments + 1);
        *argument_cursor() = arguments;
        value = integer_in_edx(arguments[-1]);
        fields()->width = value;
        if (value < 0) {
            int width = width_in_edi(value);
            flags_in_dh(fields()->flags);
            width = width_in_edi((int)(0U - (unsigned)width));
            flags = flags_in_dh(from_dh() | 8);
            fields()->width = width;
            fields()->flags = flags;
        }
        position_in_eax(position() + 1);
    }

check_precision:
    fields()->length = -1;
    if (*position() != '.')
        goto modifiers;
    position_in_eax(position() + 1);
    fields()->length = 0;
    if (*position() == '*') {
        const int *arguments = arguments_in_edx(*argument_cursor());
        arguments = arguments_in_edx(arguments + 1);
        *argument_cursor() = arguments;
        value = integer_in_edx(arguments[-1]);
        fields()->length = value;
        if (value < 0)
            fields()->length = -1;
        position_in_eax(position() + 1);
        goto modifiers;
    }

    for (;;) {
        ch = character_in_cl(*position());
        if (ch < '0' || ch > '9')
            break;
        prefix = integer_in_ecx((int)((unsigned)fields()->length * 10));
        integer_in_edx(0);
        byte_in_dl(*position());
        digit = integer_in_edx(digit_in_edx() - '0');
        value = integer_in_ecx((int)((unsigned)prefix + digit));
        position_in_eax(position() + 1);
        fields()->length = value;
    }

modifiers:
    ch = character_in_cl(*position());
    position_in_edx(position() + 1);
    if (ch < 'N')
        goto uppercase;
    if (ch <= 'N')
        goto near_pointer;
    if (ch < 'l')
        goto short_length;
    if (ch <= 'l' || ch == 'w')
        goto long_length;
    return position();

short_length:
    if (current_modifier() == 'h')
        goto set_short;
    return position();

uppercase:
    ch = current_modifier();
    if (ch < 'F')
        goto unchanged;
    if (ch <= 'F')
        goto far_pointer;
    if (ch == 'L')
        goto long_pointer;
    return position();

long_length:
    flags = byte_in_dl(fields()->flags | 0x20);
    position_in_eax(position() + 1);
    fields()->flags = flags;
    return position();

set_short:
    flags = character_in_cl(fields()->flags | 0x10);
    position_in_eax(modifier_end());
    fields()->flags = flags;
    return position();

long_pointer:
    *(volatile unsigned char *)&fields()->flags |= 0x40;
finish_pointer:
    position_in_eax(modifier_end());
    return position();

far_pointer:
    *(volatile unsigned char *)&fields()->flags |= 0x80;
    goto finish_pointer;

near_pointer:
    flags = spec_flags_in_ch(fields()->flags | 0x40);
    position_in_eax(modifier_end());
    fields()->flags = flags;
unchanged:
    return position();
}

/* Retain the original byte registers for the two sign flag updates. */
extern unsigned char character_in_bl(unsigned char);
#pragma aux character_in_bl = parm [bl] value [bl] modify exact [];
extern unsigned char flags_in_ch(unsigned char);
#pragma aux flags_in_ch = parm [ch] value [ch] modify exact [];
extern unsigned char flags_in_bh(unsigned char);
#pragma aux flags_in_bh = parm [bh] value [bh] modify exact [];
extern unsigned char flags_in_cl(unsigned char);
#pragma aux flags_in_cl = parm [cl] value [cl] modify exact [];

static const char *evalflags(const char *format, FormatState *state)
{
    state->flags = 0;
    for (;;) {
        unsigned char character = character_in_bl(*format);
        if (character == '-')
            *(volatile unsigned char *)&state->flags |= 8;
        else if (character == '#')
            *(volatile unsigned char *)&state->flags |= 1;
        else if (character == '+') {
            unsigned char updated = flags_in_ch(state->flags);
            unsigned char without_space;
            updated = flags_in_ch(updated | 4);
            without_space = character_in_bl(updated);
            /* The original writes the plus flag before clearing the space flag. */
            *(volatile unsigned char *)&state->flags = updated;
            without_space = character_in_bl(without_space & ~2);
            state->flags = without_space;
        } else if (character == ' ') {
            unsigned char previous = flags_in_bh(state->flags);
            if (!(previous & 4)) {
                unsigned char updated = flags_in_cl(previous);
                updated = flags_in_cl(updated | 2);
                state->flags = updated;
            }
        } else if (character == '0')
            state->pad = character;
        else
            return format;
        ++format;
    }
}

/* Register ABI for the segmented scan used by the format engine. */
extern unsigned keep_offset(unsigned);
#pragma aux keep_offset = parm [edx] value [edx] modify exact [];
extern unsigned keep_count(unsigned);
#pragma aux keep_count = parm [eax] value [eax] modify exact [];
extern unsigned current_selector(void);
#pragma aux current_selector = "" value [esi] modify exact [];
extern unsigned current_limit(void);
#pragma aux current_limit = "" value [edi] modify exact [];
extern unsigned current_offset(void);
#pragma aux current_offset = "" value [edx] modify exact [];
extern unsigned current_length(void);
#pragma aux current_length = "" value [eax] modify exact [];
/* Reserve the live scan registers, then bind the arguments in C. */
extern void begin_scan(void);
#pragma aux begin_scan = "" modify exact [esi edi];
extern void selector_in_esi(unsigned);
#pragma aux selector_in_esi = parm [esi] modify exact [];
extern void limit_in_edi(unsigned);
#pragma aux limit_in_edi = parm [edi] modify exact [];
/* Read one byte through the caller-supplied segment selector. */
extern unsigned char __far *scan_byte_address(unsigned);
#pragma aux scan_byte_address = parm [ebx] value [es ebx] modify exact [];
extern unsigned char scan_byte_value(unsigned char);
#pragma aux scan_byte_value = parm [cl] value [cl] modify exact [];
extern void scan_byte_selector(unsigned short);
#pragma aux scan_byte_selector = parm [es] modify exact [es];

static unsigned far_strlen(unsigned, unsigned, unsigned);
#pragma aux far_strlen modify exact [eax ebx edx];
static unsigned far_strlen(unsigned offset, unsigned selector, unsigned limit)
{
    begin_scan();
    selector_in_esi(selector);
    limit_in_edi(limit);
    keep_offset(offset);
    keep_count(0);
    for (;;) {
        unsigned char ch;
        scan_byte_selector(current_selector());
        ch = scan_byte_value(*scan_byte_address(current_offset()));
        keep_offset(current_offset() + 1);
        if (!ch)
            break;
        if (current_length() == current_limit())
            break;
        keep_count(current_length() + 1);
    }
    return current_length();
}

/* Watcom shares the narrow scan epilogue with the wide scan. */
extern unsigned word_scan_selector(void);
#pragma aux word_scan_selector = "" value [ecx] modify exact [];
extern unsigned word_scan_limit(void);
#pragma aux word_scan_limit = "" value [esi] modify exact [];
/* The wide scan uses ECX for the selector and ESI for the limit. */
extern void selector_in_ecx(unsigned);
#pragma aux selector_in_ecx = parm [ecx] modify exact [];
extern void limit_in_esi(unsigned);
#pragma aux limit_in_esi = parm [esi] modify exact [];
extern void begin_word_scan(void);
#pragma aux begin_word_scan = "" modify exact [ecx esi];
extern unsigned short __far *scan_word_address(unsigned);
#pragma aux scan_word_address = parm [ebx] value [es ebx] modify exact [];
extern unsigned short scan_word_value(unsigned short);
#pragma aux scan_word_value = parm [di] value [di] modify exact [];
extern void scan_word_selector(unsigned short);
#pragma aux scan_word_selector = parm [es] modify exact [es];

static unsigned far_other_strlen(unsigned, unsigned, unsigned);
#pragma aux far_other_strlen modify exact [eax ebx edx];
static unsigned far_other_strlen(unsigned offset, unsigned selector, unsigned limit)
{
    begin_word_scan();
    selector_in_ecx(selector);
    limit_in_esi(limit);
    keep_offset(offset);
    keep_count(0);
    for (;;) {
        unsigned short ch;
        scan_word_selector(word_scan_selector());
        ch = scan_word_value(*scan_word_address(current_offset()));
        keep_offset(current_offset() + 2);
        if (!ch || current_length() == word_scan_limit())
            break;
        keep_count(current_length() + 1);
    }
    return current_length();
}

/* Format pointer components and signed 16.16 values for the printf engine. */
extern char *itoa(int, char *, int);
#pragma aux itoa modify exact [eax edx ebx];

/* Bind cursor updates and byte loads to the formatter registers. */
extern void cursor_to_ebx(char *);
#pragma aux cursor_to_ebx = "" parm [ebx] modify exact [];
extern void int_to_eax(int);
#pragma aux int_to_eax = "" parm [eax] modify exact [];
extern void cursor_to_edx(char *);
#pragma aux cursor_to_edx = "" parm [edx] modify exact [];
extern void cursor_to_ecx(char *);
#pragma aux cursor_to_ecx = "" parm [ecx] modify exact [];
extern char numeric_byte_in_al(char);
#pragma aux numeric_byte_in_al = "" parm [al] value [al] modify exact [];
extern char byte_in_ah(char);
#pragma aux byte_in_ah = "" parm [ah] value [ah] modify exact [];
extern char *fixed_following(void);
#pragma aux fixed_following = "" value [edx] modify exact [];

/* Watcom's formatter uses ECX, ESI, EDI and EBP for these two loops. */
extern void hex_radix_to_ebx(int, char *);
#pragma aux hex_radix_to_ebx = parm [ebx] [edx] modify exact [edx ecx esi edi];
extern char *hex_buffer(void);
#pragma aux hex_buffer = value [edx] modify exact [];
extern int hex_radix(void);
#pragma aux hex_radix = value [ebx] modify exact [];
extern void set_scan_count(unsigned);
#pragma aux set_scan_count = parm [ecx] modify exact [];
extern unsigned strlen(const char *);
#pragma intrinsic(strlen)
extern unsigned scan_count_value(void);
#pragma aux scan_count_value = value [ecx] modify exact [];
extern void hex_begin_in_edi(char *);
#pragma aux hex_begin_in_edi = parm [edi] modify exact [];
extern char *hex_begin(void);
#pragma aux hex_begin = value [edi] modify exact [];
extern char *hex_source(void);
#pragma aux hex_source = value [edx] modify exact [];
extern char *hex_target(void);
#pragma aux hex_target = value [ebx] modify exact [];
extern int current_hex_width(void);
#pragma aux current_hex_width = value [eax] modify exact [];
extern int remaining_hex(void);
#pragma aux remaining_hex = "" value [esi] modify exact [];
extern void remaining_in_esi(int);
#pragma aux remaining_in_esi = "" parm [esi] modify exact [];
extern char digit_in_cl(char);
#pragma aux digit_in_cl = "" parm [cl] value [cl] modify exact [];

static void fmt4hex(long, char *, int);
#pragma aux fmt4hex modify exact [eax edx ebx];
static void fmt4hex(long number, char *out, int width)
{
    char digit;
    volatile int field_width;

    field_width = width;
    hex_radix_to_ebx(16, out);
    hex_begin_in_edi(out);
    itoa(number, hex_buffer(), hex_radix());
    /* The intrinsic scans the buffer while ES matches DS. */
    set_scan_count(strlen(hex_begin()));
    int_to_eax(field_width);
    remaining_in_esi(scan_count_value());
    hex_begin_in_edi(out);
    int_to_eax(current_hex_width() - 1);
    cursor_to_edx(out + scan_count_value());
    cursor_to_ebx(out + current_hex_width());
    goto check_hex_source;
    do {
        cursor_to_edx(hex_source() - 1);
        remaining_in_esi(remaining_hex() - 1);
        digit = digit_in_cl(*hex_source());
        int_to_eax(current_hex_width() - 1);
        *hex_target() = digit;
        cursor_to_ebx(hex_target() - 1);
check_hex_source:;
    } while (hex_source() != hex_begin());

    cursor_to_edx(out + current_hex_width());
    while (current_hex_width() >= 0) {
        int_to_eax(current_hex_width() - 1);
        *hex_source() = '0';
        cursor_to_edx(hex_source() - 1);
    }
    out[field_width] = '\0';
}

/* Reserve the output and specification registers for C bindings. */
extern void begin_fixed(void);
#pragma aux begin_fixed = "" modify exact [ecx esi];
extern void spec_in_esi(FormatState *);
#pragma aux spec_in_esi = parm [esi] modify exact [];
extern void magnitude_to_edx(unsigned long);
#pragma aux magnitude_to_edx = "" parm [edx] modify exact [];
extern char *fixed_signed_start(void);
#pragma aux fixed_signed_start = value [eax] modify exact [];
extern unsigned long fixed_magnitude(void);
#pragma aux fixed_magnitude = value [edx] modify exact [];
extern FormatState *fixed_spec(void);
#pragma aux fixed_spec = value [esi] modify exact [];
extern void radix_in_ebx(int);
#pragma aux radix_in_ebx = parm [ebx] modify exact [];
extern void word_in_ax(unsigned short);
#pragma aux word_in_ax = parm [ax] modify exact [];
extern long fixed_integer(void);
#pragma aux fixed_integer = value [eax] modify exact [];
extern char *fixed_integer_buffer(void);
#pragma aux fixed_integer_buffer = value [edx] modify exact [];
extern int fixed_radix(void);
#pragma aux fixed_radix = value [ebx] modify exact [];
extern char *fixed_start(void);
#pragma aux fixed_start = value [ebx] modify exact [];
extern char *fixed_output(void);
#pragma aux fixed_output = value [ecx] modify exact [];

extern int fixed_digits_written(void);
#pragma aux fixed_digits_written = value [eax] modify exact [];
/* Multiply the 16-bit fractional residue by ten and take its integer part. */
extern unsigned long product_in_edx(unsigned long);
#pragma aux product_in_edx = "" parm [edx] value [edx] modify exact [];
extern unsigned long fraction_in_edi(unsigned long);
#pragma aux fraction_in_edi = "" parm [edi] value [edi] modify exact [];
extern char fraction_in_dl(char);
#pragma aux fraction_in_dl = "" parm [dl] value [dl] modify exact [];
extern void cursor_to_eax(char *);
#pragma aux cursor_to_eax = "" parm [eax] modify exact [];
extern char *next_fixed_byte(void);
#pragma aux next_fixed_byte = value [eax] modify exact [];

static void FixedPoint_Format(char *, long, FormatState *);
#pragma aux FixedPoint_Format modify exact [eax edx ebx];
static void FixedPoint_Format(char *out, long number, FormatState *spec)
{
    volatile union {
        unsigned long bits;
        unsigned char bytes[4];
        unsigned short words[2];
    } magnitude;
    char digit;

    begin_fixed();
    cursor_to_ecx(out);
    spec_in_esi(spec);
    magnitude_to_edx(number);
    magnitude.bits = fixed_magnitude();
    if ((long)fixed_magnitude() < 0) {
        magnitude_to_edx(0UL - fixed_magnitude());
        cursor_to_ecx(fixed_signed_start() + 1);
        *fixed_signed_start() = '-';
        magnitude.bits = fixed_magnitude();
    }
    if (fixed_spec()->length == -1)
        fixed_spec()->length = 4;

    radix_in_ebx(10);
    int_to_eax(0);
    magnitude_to_edx((unsigned long)fixed_output());
    word_in_ax(magnitude.words[1]);
    itoa(fixed_integer(), fixed_integer_buffer(), fixed_radix());
    cursor_to_ebx(fixed_output());
    for (;;) {
        digit = byte_in_ah(*fixed_output());
        cursor_to_edx(fixed_output() + 1);
        if (!digit)
            break;
        cursor_to_ecx(fixed_following());
    }

    if (fixed_spec()->length) {
        *fixed_output() = '.';
        int_to_eax(0);
        cursor_to_ecx(fixed_following());
        goto check_fraction_length;
        do {
            magnitude.words[1] = (unsigned short)product_in_edx(0);
            magnitude.bits = product_in_edx(fraction_in_edi(magnitude.bits) * 10);
            digit = fraction_in_dl((char)magnitude.bytes[2]);
            digit = fraction_in_dl(digit + '0');
            int_to_eax(fixed_digits_written() + 1);
            *fixed_output() = digit;
            cursor_to_ecx(fixed_output() + 1);
check_fraction_length:;
        } while (fixed_digits_written() < fixed_spec()->length);
        *fixed_output() = '\0';
    }

    /* Round from the first discarded fractional bit and propagate any carry. */
    if (magnitude.bytes[1] & 0x80) {
        for (;;) {
            if (fixed_output() == fixed_start()) {
                cursor_to_ecx(fixed_start() + 1);
                *fixed_start() = '1';
                for (;;) {
                    digit = fraction_in_dl(*fixed_output());
                    cursor_to_eax(fixed_output() + 1);
                    if (digit != '0')
                        break;
                    cursor_to_ecx(next_fixed_byte());
                }
                if (digit == '.') {
                    *fixed_output() = '0';
                    cursor_to_ecx(next_fixed_byte() + 1);
                    *next_fixed_byte() = digit;
                    while (*fixed_output() == '0')
                        cursor_to_ecx(fixed_output() + 1);
                }
                *fixed_output() = '0';
                cursor_to_ecx(fixed_output() + 1);
                *fixed_output() = '\0';
                break;
            }
            cursor_to_ecx(fixed_output() - 1);
            if (*fixed_output() == '.')
                cursor_to_ecx(fixed_output() - 1);
            digit = numeric_byte_in_al(*fixed_output());
            if (digit != '9') {
                *fixed_output() = byte_in_ah(digit + 1);
                break;
            }
            *fixed_output() = '0';
        }
    }
}

struct FormatArguments;

/* The original callback returns a segmented text pointer in DX:EAX. */
typedef char __far *FloatFormatter(char *, struct FormatArguments *, FormatState *);
#pragma aux FloatFormatter parm [eax] [edx] [ebx] value [dx eax] modify exact [eax edx ebx ecx];
extern FloatFormatter *__EFG_printf;

static char __far *float_format(char *, struct FormatArguments *, FormatState *);
#pragma aux float_format parm [eax] [edx] [ebx] value [dx eax] modify exact [eax edx ebx ecx];
static char __far *float_format(char *buffer, struct FormatArguments *arguments, FormatState *state)
{
    return __EFG_printf(buffer, arguments, state);
}

/* Convert one printf argument into text and update the output specification. */

extern char *keep_integer_text(char *);
#pragma aux keep_integer_text = "" parm [eax] value [eax] modify exact [];
extern char *ltoa(long, char *, int);
#pragma aux ltoa modify exact [eax ebx edx];
extern char *ultoa(unsigned long, char *, int);
#pragma aux ultoa modify exact [eax ebx edx];

/* Keep C argument traversal and formatting in the original register ABI. */
extern unsigned char in_ah(unsigned char);
#pragma aux in_ah = "" parm [ah] value [ah] modify exact [];
extern unsigned char in_al(unsigned char);
#pragma aux in_al = "" parm [al] value [al] modify exact [];
extern unsigned char in_dh(unsigned char);
#pragma aux in_dh = "" parm [dh] value [dh] modify exact [];
extern unsigned char in_dl(unsigned char);
#pragma aux in_dl = "" parm [dl] value [dl] modify exact [];
extern long in_eax(long);
#pragma aux in_eax = "" parm [eax] value [eax] modify exact [];
extern long in_ebx(long);
#pragma aux in_ebx = "" parm [ebx] value [ebx] modify exact [];
extern void output_in_edi(char *);
#pragma aux output_in_edi = "" parm [edi] modify exact [];
extern long in_edx(long);
#pragma aux in_edx = "" parm [edx] value [edx] modify exact [];
extern long in_ecx(long);
#pragma aux in_ecx = "" parm [ecx] value [ecx] modify exact [];

extern unsigned char **conversion_argument_list(void);
#pragma aux conversion_argument_list = "" value [edx] modify exact [];
extern unsigned char *cursor_in_eax(unsigned char *);
#pragma aux cursor_in_eax = "" parm [eax] value [eax] modify exact [];
extern unsigned char *cursor_in_ebx(unsigned char *);
#pragma aux cursor_in_ebx = "" parm [ebx] value [ebx] modify exact [];
extern unsigned char *cursor_in_ecx(unsigned char *);
#pragma aux cursor_in_ecx = "" parm [ecx] value [ecx] modify exact [];
extern unsigned short word_in_dx(unsigned short);
#pragma aux word_in_dx = "" parm [dx] value [dx] modify exact [];
extern unsigned char in_bh(unsigned char);
#pragma aux in_bh = "" parm [bh] value [bh] modify exact [];
extern unsigned char in_bl(unsigned char);
#pragma aux in_bl = "" parm [bl] value [bl] modify exact [];
extern void offset_in_edi(long);
#pragma aux offset_in_edi = "" parm [edi] modify exact [];

extern void state_in_esi(FormatState *);
#pragma aux state_in_esi = "" parm [esi] modify exact [];
extern FormatState *state(void);
#pragma aux state = value [esi] modify exact [];
extern char *output(void);
#pragma aux output = value [edi] modify exact [];
extern unsigned char current_type(void);
#pragma aux current_type = value [al] modify exact [];
extern unsigned char old_flags_in_ah(void);
#pragma aux old_flags_in_ah = value [ah] modify exact [];
extern unsigned char old_flags_in_al(void);
#pragma aux old_flags_in_al = value [al] modify exact [];

/* Keep the state pointer in ESI when copying a selector to DX or ES.
   At the fixed-point return EBX is free for the same purpose. The text
   offset travels separately in ECX. */
extern char __far *result_address(void);
#pragma aux result_address = value [es esi] modify exact [];
extern void string_argument(char __far *);
#pragma aux string_argument = parm [esi dx] modify exact [];
extern char __far *fixed_address(void);
#pragma aux fixed_address = value [ds ebx] modify exact [];
extern void set_fixed_segment(char __far *);
#pragma aux set_fixed_segment = parm [es ebx] modify exact [es];
extern char __far *data_address(void);
#pragma aux data_address = value [ds esi] modify exact [];
extern void set_text_segment(char __far *);
#pragma aux set_text_segment = parm [es esi] modify exact [es];
extern void string_segment_to_es(unsigned);
#pragma aux string_segment_to_es = parm [es] modify exact [es];
extern unsigned char __far *conversion_text(void);
#pragma aux conversion_text = value [es ecx] modify exact [];
/* The output buffer becomes the second itoa/ltoa argument. */
extern void integer_buffer_to_edx(char *);
#pragma aux integer_buffer_to_edx = parm [edx] modify exact [eax ebx ecx esi];

extern void *buffer_argument(void);
#pragma aux buffer_argument = value [eax] modify exact [];
extern long fixed_argument(void);
#pragma aux fixed_argument = value [edx] modify exact [];
extern void *remaining_arguments(void);
#pragma aux remaining_arguments = value [edx] modify exact [];
extern FormatState *converter_state(void);
#pragma aux converter_state = value [ebx] modify exact [];
extern char *integer_buffer(void);
#pragma aux integer_buffer = value [edx] modify exact [];
extern unsigned current_base(void);
#pragma aux current_base = value [ebx] modify exact [];
extern unsigned length_offset(void);
#pragma aux length_offset = value [eax] modify exact [];
extern unsigned length_selector(void);
#pragma aux length_selector = value [edx] modify exact [];
extern unsigned length_limit(void);
#pragma aux length_limit = value [ebx] modify exact [];

extern unsigned string_offset(void);
#pragma aux string_offset = value [ecx] modify exact [];
extern unsigned short string_segment(void);
#pragma aux string_segment = value [dx] modify exact [];
extern unsigned char string_flags(void);
#pragma aux string_flags = value [bh] modify exact [];

extern unsigned long hex_number(void);
#pragma aux hex_number = value [eax] modify exact [];

extern int retain_total(int);
#pragma aux retain_total = parm [eax] value [eax] modify exact [eax];
extern char current_digit(void);
#pragma aux current_digit = value [dl] modify exact [];
extern int total_length(void);
#pragma aux total_length = value [eax] modify exact [];
/* The width subtraction consumes the previous length in EBP. Leave
   EBX and EDI available for the field width and conversion buffer. */
extern int precision_in_edx(int);
#pragma aux precision_in_edx = "" parm [edx] value [edx] modify exact [ebx edi];
extern void *return_offset(void);
#pragma aux return_offset = value [eax] modify exact [];

/* Snapshot the null-string pointer and numeric flag in the conversion frame. */

static void *formstring(char *buffer, void *args, FormatState *spec, const char *null_text)
{
    unsigned char kind, flags;
    int wanted, actual;
    long number;
    unsigned long magnitude;
    char first;
    char *target;
    FormatState *current;
    ConversionFrame frame;
    char __far *data;

    output_in_edi(buffer);
    state_in_esi(spec);
    frame.null_text = null_text;
    in_ebx(1);
    data = data_address();
    in_ecx((long)output());
    frame.numeric = current_base();
    set_text_segment(data);
    current = state();
    kind = current->type;
    current->precision_zeroes = 0;
    if (kind < 'i')
        goto uppercase_argument;
    if (kind <= 'i')
        goto numeric_precision;
    if (kind < 'u')
        goto octal_argument;
    if (kind <= 'u')
        goto unsigned_argument;
    if (kind == 'x')
        goto unsigned_argument;
    goto dispatch;

octal_argument:
    if (current_type() == 'o')
        goto unsigned_argument;
    goto dispatch;

uppercase_argument:
    kind = current_type();
    if (kind < 'X')
        goto dispatch;
    if (kind <= 'X')
        goto unsigned_argument;
    if (kind == 'd')
        goto numeric_precision;
    goto dispatch;

unsigned_argument:
    flags = in_ah(state()->flags);
    if (flags & 0x20) {
        unsigned char *cursor = cursor_in_ebx(*conversion_argument_list());
        cursor = cursor_in_ebx(cursor + 4);
        *conversion_argument_list() = cursor;
        magnitude = *(unsigned long *)(cursor - 4);
    } else if (flags & 0x10) {
        unsigned char *cursor = cursor_in_eax(*conversion_argument_list());
        cursor = cursor_in_eax(cursor + 4);
        *conversion_argument_list() = cursor;
        magnitude = *(unsigned short *)(cursor - 4);
    } else {
        unsigned char *cursor = *conversion_argument_list();
        cursor += sizeof(unsigned);
        *conversion_argument_list() = cursor;
        magnitude = *(unsigned *)(cursor - sizeof(unsigned));
    }
    state()->flags &= ~6;
numeric_precision:
    if (state()->length != -1)
        state()->pad = ' ';

dispatch:
    kind = in_al(state()->type);
    in_ebx(10);
    if (kind < 'e')
        goto uppercase_conversions;
    if (kind <= 'e')
        goto floating;
    if (kind < 'o')
        goto lower_float;
    if (kind <= 'o')
        goto octal;
    if (kind < 's')
        goto lower_pointer;
    if (kind <= 's')
        goto string;
    if (kind < 'u')
        goto unknown;
    if (kind <= 'u')
        goto unsigned_digits;
    if (kind == 'x')
        goto hexadecimal;
    goto unknown;

lower_pointer:
    if (current_type() == 'p')
        goto pointer;
    goto unknown;

lower_float:
    kind = current_type();
    if (kind < 'g')
        goto fixed_point;
    if (kind <= 'g')
        goto floating;
    if (kind == 'i')
        goto signed_digits;
    goto unknown;

uppercase_conversions:
    kind = current_type();
    if (kind < 'P')
        goto upper_float;
    if (kind <= 'P')
        goto pointer;
    if (kind < 'X')
        goto upper_string;
    if (kind <= 'X')
        goto hexadecimal;
    if (kind < 'c')
        goto unknown;
    if (kind <= 'c')
        goto character;
    goto signed_digits;

upper_string:
    if (current_type() == 'S')
        goto string;
    goto unknown;

upper_float:
    kind = current_type();
    if (kind < 'F')
        goto upper_exponent;
    if (kind <= 'F')
        goto fixed_point;
    if (kind == 'G')
        goto floating;
    goto unknown;

upper_exponent:
    if (current_type() == 'E')
        goto floating;
    goto unknown;

fixed_point:
    if (!(state()->flags & 0x10))
        goto floating;
    {
        unsigned char *cursor = cursor_in_ebx(*conversion_argument_list());
        cursor = cursor_in_ebx(cursor + 4);
        *conversion_argument_list() = cursor;
        in_eax((long)output());
        in_edx(*(long *)(cursor - 4));
        in_ebx((long)state());
    }
    FixedPoint_Format(buffer_argument(), fixed_argument(), converter_state());
    in_ebx(-1);
    data = fixed_address();
    string_argument(data_address());
    set_fixed_segment(data);
    in_eax((long)output());
    in_ecx((long)output());
    goto measure_far_bytes;

floating:
    in_eax((long)output());
    in_ebx((long)state());
    float_format(buffer_argument(), remaining_arguments(), converter_state());
    in_ebx(-1);
    string_segment_to_es(length_selector());
    in_ecx(length_offset());
    goto measure_far_bytes;

octal:
    flags = in_al(state()->flags);
    in_ebx(8);
    if (flags & 1) {
        *output() = '0';
        output_in_edi(output() + 1);
    }
    number = in_eax(magnitude);
    target = (char *)in_edx((long)output());
    /* Preserve the two distinct ltoa calls in the original output paths. */
    keep_integer_text(ltoa(number, target, current_base()));

check_zero_precision:
    if (!state()->length && *output() == '0')
        *conversion_text() = 0;
measure_numeric:
    in_ebx(-1);
    string_argument(result_address());
    in_eax(string_offset());
measure_far_bytes:
    far_strlen(length_offset(), length_selector(), length_limit());
    goto numeric_prefix;

signed_digits:
    flags = in_al(state()->flags);
    if (!(flags & 0x20))
        goto signed_short;
    {
        unsigned char *cursor = *conversion_argument_list();
        cursor += sizeof(long);
        *conversion_argument_list() = cursor;
        integer_buffer_to_edx(output());
        in_eax(*(long *)(cursor - sizeof(long)));
    }
write_integer_digits:
    ltoa(length_offset(), integer_buffer(), current_base());
    goto check_zero_precision;
signed_short:
    if (old_flags_in_al() & 0x10) {
        unsigned char *cursor = cursor_in_eax(*conversion_argument_list());
        cursor = cursor_in_eax(cursor + 4);
        *conversion_argument_list() = cursor;
        in_edx((long)output());
        in_eax(*(short *)(cursor - 4));
        goto write_integer_digits;
    }
    {
        unsigned char *cursor = *conversion_argument_list();
        cursor += sizeof(long);
        *conversion_argument_list() = cursor;
        integer_buffer_to_edx(output());
        number = in_eax(*(long *)(cursor - sizeof(long)));
        itoa((int)number, integer_buffer(), current_base());
    }
    goto check_zero_precision;

string:
    flags = in_ah(state()->flags);
    if (!(flags & 0x80))
        goto near_string;
    {
        unsigned char *cursor = cursor_in_ecx(*conversion_argument_list());
        cursor = cursor_in_ecx(cursor + 8);
        *conversion_argument_list() = cursor;
        word_in_dx(*(unsigned short *)(cursor - 4));
        in_ecx(*(unsigned long *)(cursor - 8));
    }
    if (string_offset() || string_segment()) {
        string_segment_to_es(length_selector());
        goto prepare_string_length;
    }
null_string:
    data = data_address();
    in_ecx((long)frame.null_text);
    set_text_segment(data);
    goto prepare_string_length;

near_string:
    if (!(old_flags_in_ah() & 0x40))
        goto default_string;
    {
        unsigned char *cursor = cursor_in_ebx(*conversion_argument_list());
        cursor = cursor_in_ebx(cursor + 4);
        *conversion_argument_list() = cursor;
        in_ecx(*(unsigned long *)(cursor - 4));
    }
    if (!string_offset())
        goto null_string;
select_near_segment:
    data = data_address();
    set_text_segment(data);
    goto prepare_string_length;
default_string:
    {
        unsigned char *cursor = cursor_in_eax(*conversion_argument_list());
        cursor = cursor_in_eax(cursor + 4);
        *conversion_argument_list() = cursor;
        in_ecx(*(unsigned long *)(cursor - 4));
    }
    if (string_offset())
        goto select_near_segment;
    data = data_address();
    in_ecx((long)frame.null_text);
    set_text_segment(data);

prepare_string_length:
    flags = in_bh(state()->flags);
    kind = in_al(state()->type);
    offset_in_edi(0);
    flags = in_bh(flags & 0xf9);
    frame.numeric = 0;
    state()->flags = flags;
    if (kind != 'S')
        goto terminated_string;
    if (string_flags() & 0x20) {
        in_eax(0);
        word_in_ax(*(unsigned short __far *)conversion_text());
        in_ecx(string_offset() + 2);
        goto numeric_prefix;
    }
    in_eax(0);
    in_al(*conversion_text());
    in_ecx(string_offset() + 1);
    goto numeric_prefix;
terminated_string:
    if (string_flags() & 0x20) {
        string_argument(result_address());
        in_eax(string_offset());
        in_ebx(state()->length);
        far_other_strlen(length_offset(), length_selector(), length_limit());
        goto numeric_prefix;
    }
    string_argument(result_address());
    in_eax(string_offset());
    in_ebx(state()->length);
    goto measure_far_bytes;

hexadecimal:
    if ((state()->flags & 1) && magnitude) {
        state()->prefix[0] = '0';
        kind = in_al(state()->type);
        state()->prefix[2] = 0;
        state()->prefix[1] = kind;
    }
    in_ebx(16);
unsigned_digits:
    number = in_eax(magnitude);
    target = (char *)in_edx((long)output());
    ultoa((unsigned long)number, target, current_base());
    if (state()->type != 'X')
        goto check_zero_precision;
    zupstr((unsigned char *)in_eax((long)output()));
    goto check_zero_precision;

pointer:
    if (!state()->width) {
        if (state()->flags & 0x80)
            state()->width = 13;
        else
            state()->width = 8;
    }
    state()->flags &= ~6;
    {
        unsigned char *cursor = cursor_in_eax(*conversion_argument_list());
        cursor = cursor_in_eax(cursor + 4);
        *conversion_argument_list() = cursor;
        flags = in_bl(state()->flags);
        magnitude = *(unsigned long *)(cursor - 4);
    }
    if (flags & 0x80) {
        unsigned char *cursor = cursor_in_eax((unsigned char *)length_offset() + 4);
        *conversion_argument_list() = cursor;
        in_ebx(4);
        in_eax(*(long *)(cursor - 4));
        in_edx((long)output());
        in_eax(length_offset() & 0xffff);
        fmt4hex(hex_number(), integer_buffer(), current_base());
        in_ebx(8);
        in_edx((long)(output() + 5));
        in_eax(magnitude);
        output()[4] = ':';
    } else {
        in_ebx(8);
        in_eax(magnitude);
        in_edx((long)output());
    }
    fmt4hex(hex_number(), integer_buffer(), current_base());
    if (state()->type != 'P')
        goto measure_numeric;
    zupstr((unsigned char *)in_eax((long)output()));
    goto measure_numeric;

character:
    {
        unsigned char *cursor = cursor_in_ebx(*conversion_argument_list());
        cursor = cursor_in_ebx(cursor + 4);
        *conversion_argument_list() = cursor;
        first = in_al(cursor[-4]);
    }
    output()[1] = 0;
    output()[0] = first;
    state()->length = 1;
    in_eax(1);
    flags = in_dh(state()->flags);
    offset_in_edi(0);
    flags = in_dh(flags & 0xf9);
    frame.numeric = 0;
    state()->flags = flags;
    goto numeric_prefix;

unknown:
    state()->width = 0;
    first = in_al(state()->type);
    output()[1] = 0;
    output()[0] = first;
    state()->length = 1;
    flags = in_al(state()->flags);
    offset_in_edi(0);
    flags = in_al(flags & 0xf9);
    frame.numeric = 0;
    state()->flags = flags;
    in_eax(1);

numeric_prefix:
    if (!frame.numeric)
        goto special_padding;
    if (in_dl(*conversion_text()) == '-') {
        in_ecx(string_offset() + 1);
        state()->prefix[1] = 0;
        in_eax(retain_total(total_length()) - 1);
        state()->prefix[0] = current_digit();
        goto numeric_digit_count;
    }
    flags = in_dh(state()->flags);
    if (flags & 2) {
        state()->prefix[0] = ' ';
    } else {
        if (!(flags & 4))
            goto numeric_digit_count;
        state()->prefix[0] = '+';
    }
    state()->prefix[1] = 0;

numeric_digit_count:
    wanted = in_edx(state()->length);
    actual = total_length();
    if (actual > wanted)
        state()->length = actual;
    else
        state()->precision_zeroes = in_edx(wanted - actual);

special_padding:
    if (state()->pad == '*') {
        flags = in_dl(state()->flags);
        state()->prefix[0] = 0;
        state()->flags = in_dl(flags & 0xf9);
    }

    wanted = in_ebx(state()->length);
    if (wanted == -1 || total_length() < wanted) {
        if (state()->type != 'c')
            state()->length = total_length();
    }

    in_ebx(-1);
    in_eax((long)state()->prefix);
    string_argument(data_address());
    far_strlen(length_offset(), length_selector(), length_limit());
    actual = state()->length;
    precision_in_edx(state()->precision_zeroes);
    in_eax(total_length() + actual);
    wanted = in_ebx(state()->width);
    actual = in_eax(total_length() + length_selector());
    string_argument(result_address());
    wanted = in_ebx(wanted - actual);
    in_eax(string_offset());
    state()->width = wanted;
    return return_offset();
}

extern int upper_input_value(void);
#pragma aux upper_input_value = value [eax] modify exact [];
extern int toupper(int);
#pragma aux toupper modify exact [eax];

static void zupstr(unsigned char *text)
{
    for (;;) {
        if (!*text)
            break;
        value_in_eax(0);
        byte_in_al(*text);
        *text = (unsigned char)toupper(upper_input_value());
        ++text;
    }
}
