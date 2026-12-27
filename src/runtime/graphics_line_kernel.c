/* GRAPH l0drwlinr. Combine the active device's plot and two axis
 * operations into a stack-local Bresenham loop. Each operation carries
 * its length in the preceding byte. The pixel pointer is ES:EDI.
 *
 * The empty pragmas describe Watcom's live registers. In particular
 * staged_parameters keeps the style in CX and the plot operation in ESI.
 * The step loads separately supply the near source and its far address.
 * movedata is the compiler intrinsic. Only the stack adjustment in
 * Watcom's alloca sequence needs an instruction in a pragma.
 */
extern unsigned space_ebx(unsigned);
#pragma aux space_ebx = parm nomemory [ebx] value [ebx] modify exact nomemory [];
extern void staged_parameters(int);
#pragma aux staged_parameters = parm [ecx] modify exact [eax ebx edx];
extern unsigned segment_ecx(unsigned);
#pragma aux segment_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [];
extern int style_ecx(int);
#pragma aux style_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [];

typedef unsigned char Byte;
typedef void (*Fragment)(void);
extern Fragment active_plot(Fragment);
#pragma aux active_plot = parm nomemory [esi] value [esi] modify exact nomemory [];
extern unsigned char *dest_ptr(unsigned char *);
#pragma aux dest_ptr = parm nomemory [edi] value [edi] modify exact nomemory [];
extern Fragment si_step(void);
#pragma aux si_step = value [esi] modify exact [];
extern unsigned int copy_count(unsigned, unsigned, unsigned);
#pragma aux copy_count = parm nomemory [ecx] [eax] [edx] value [ecx] modify exact nomemory [];
extern unsigned int copy_source(unsigned, unsigned, Fragment);
#pragma aux copy_source = parm nomemory [eax] [ecx] [esi] value [eax] modify exact nomemory [];
extern int frame_bytes(int);
#pragma aux frame_bytes = parm nomemory [eax] value [eax] modify exact nomemory [];
extern short current_style(void);
#pragma aux current_style = value [cx] modify exact [];
extern Byte *line_top(Byte *);
#pragma aux line_top = parm nomemory [eax] value [eax] modify exact nomemory [];
extern unsigned short code_segment(const void __far *);
#pragma aux code_segment = parm nomemory [eax dx] value [dx] modify exact nomemory [edi];
extern unsigned short step_inputs(Fragment, Fragment, unsigned short);
#pragma aux step_inputs = parm [eax] [esi] [dx] value [dx] modify exact [];
extern Fragment step_offset(void);
#pragma aux step_offset = value [eax] modify exact [];
extern Fragment step_src(void);
#pragma aux step_src = value [esi] modify exact [];
extern Byte *end_prefix(Byte *);
#pragma aux end_prefix = parm [ebx] value [ebx] modify exact [eax];

typedef void Line(Byte __far *, int, int, int, int, int);
#pragma aux Line parm [es edi] [eax] [ebx] [ecx] [esi] [edx] modify exact [eax ebx ecx edx esi edi es];
extern short _ErrorStatus;
extern unsigned _GetStackLow(void);
#pragma aux _GetStackLow modify exact [eax];
extern unsigned long stack_top(void);
#pragma aux stack_top = value [esp] modify exact [];
extern unsigned long in_eax(unsigned long);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];
extern void *reserve(unsigned);
#pragma aux reserve = "sub esp,eax" parm nomemory [eax] value [esp] modify exact nomemory [esp];

extern void movedata(unsigned, unsigned, unsigned, unsigned, unsigned);
#pragma intrinsic(movedata)
extern unsigned short FP_SEG(const void __far *);
#pragma aux FP_SEG = parm caller [eax dx] value [dx];

#define LENGTH(fn) (((const Byte *)(fn))[-1])
#define COPY_TO_BUFFER(fn) \
    dst = dest_ptr(p); \
    source = copy_source(cs, segment, fn); \
    n = copy_count(phase.count, source, segment); \
    movedata(source, (unsigned)step, segment, (unsigned)dst, n); \
    p += phase.count

#define COPY_PLOT(fn, bytes) \
    phase.count = (bytes); \
    segment = segment_ecx(FP_SEG(p)); \
    step = (fn); \
    cs = code_segment(fn); \
    COPY_TO_BUFFER(step)
#define COPY_STEP(op, bytes) \
    phase.count = (bytes); \
    dseg = FP_SEG(p); \
    dseg = step_inputs((op), *(volatile Fragment *)&(op), dseg); \
    segment = segment_ecx(dseg); \
    step = step_src(); \
    cs = code_segment(step_offset()); \
    COPY_TO_BUFFER(step)

void _L0DrawLine(unsigned offset, unsigned selector, int color, int pattern,
                 short mask, short major, short minor,
                 Fragment move_major, Fragment move_minor, Fragment plot)
{
    /* The three lengths occupy separate four-byte stack slots. */
    struct LineFrame {
        Byte *start;
        Line *draw;
        unsigned count;
        unsigned offset;
        int color, pattern;
        unsigned selector;
        Byte len_minor; Byte pad1[3];
        Byte len_major; Byte pad2[3];
        Byte len_plot; Byte pad3[3];
    } phase;
    unsigned segment, source, n;
    Byte *dst;
    unsigned short cs, dseg;
    Fragment step;
    Byte *p, *head;
    short size;
    int bytes;
    unsigned space;

    plot = active_plot(plot);
    phase.selector = selector;
    phase.offset = offset;
    phase.color = color;
    phase.pattern = pattern;
    staged_parameters(pattern);

    phase.len_plot = LENGTH(plot);
    phase.len_minor = LENGTH(move_minor);
    phase.len_major = LENGTH(move_major);
    size = (phase.len_plot + phase.len_minor + phase.len_major + 28) & ~3;
    space = space_ebx(in_eax(stack_top()) - _GetStackLow());
    bytes = frame_bytes(size);
    if (space - bytes <= 0x100) {
        _ErrorStatus = -5;
        return;
    }
    head = (Byte *)reserve((bytes + 3) & ~3);
    head = line_top(head);
    phase.draw = (Line *)head;
    p = (Byte *)stack_top();
    phase.start = head;

    /* A solid line omits the rotate and conditional skip. */
    if (style_ecx(current_style()) != -1) {
        *head = 0x66;
        p = head + 1;
        *p++ = 0xd1;
        *p++ = 0xc3;
        *p++ = 0x73;
        *p++ = phase.len_plot;
    }
    plot = si_step();
    COPY_PLOT(plot, phase.len_plot);

    /* Stop after the last pixel, then advance the major axis. */
    *p++ = 0x4a;
    *p++ = 0x7c;
    *p++ = phase.len_major + phase.len_minor + 16;
    COPY_STEP(move_major, phase.len_major);

    /* Subtract the minor delta. A positive error repeats the loop.
     * Otherwise add back the major delta and take the minor step. */
    *p++ = 0x81;
    *p++ = 0xee;
    *(int *)p = minor;
    p += 4;
    *p++ = 0x7f;
    *p = phase.start - p - 1;
    ++p;
    *p++ = 0x81;
    *p++ = 0xc6;
    p = end_prefix(p);
    *(int *)p = in_eax(major);
    p += 4;
    COPY_STEP(move_minor, phase.len_minor);
    *p++ = 0xeb;
    *p = phase.start - p - 1;
    ++p;
    *p++ = 0xc3;

    phase.draw((Byte __far *)((__segment)phase.selector :> (Byte *)phase.offset),
               (short)phase.color, (short)phase.pattern, mask, major >> 1, major >> 1);
}
