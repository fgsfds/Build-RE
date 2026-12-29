/* Inclusive line and rectangle clipping for the GRAPH device coordinate space.
 * Bits 0..3 mean above, below, right and left. A common bit rejects a pair. */
typedef unsigned char Byte;
typedef struct {
    short width, height, columns, rows, colors, bits;
    short pages, mode, adapter, monitor, memory;
    void *device;
    short left, right, top, bottom;
} Configuration;
extern Configuration _ConfigBuffer;
extern short _ErrorStatus;
extern int abs(int);
#pragma intrinsic(abs);

Byte _L1OutCode(int xi, int yi)
{
    short x = xi, y = yi;
    Byte bits = 0;
    if (x < _ConfigBuffer.left)
        bits = 8;
    else if (x > _ConfigBuffer.right)
        bits = 4;
    if (y < _ConfigBuffer.top)
        bits |= 1;
    else if (y > _ConfigBuffer.bottom)
        bits |= 2;
    if (bits)
        _ErrorStatus = 2;
    return bits;
}

/* Empty register contracts constrain WCC386 without supplying instructions.
 * Use the low half of each coordinate even when the caller leaves high bits. */
extern int in_eax(int x);
#pragma aux in_eax = parm [eax] value [eax] modify exact [];
extern int in_ebx(int value);
#pragma aux in_ebx = parm [ebx] value [ebx] modify exact [];
extern short low_word_in_ax(int value);
#pragma aux low_word_in_ax = parm [eax] value [ax] modify exact [eax];
extern int in_edx(int value);
#pragma aux in_edx = parm [edx] value [edx] modify exact [];
extern void distance_in_ebx(int distance);
#pragma aux distance_in_ebx = parm [ebx] modify exact [];
extern void distance_in_ecx(int distance);
#pragma aux distance_in_ecx = parm [ecx] modify exact [];
extern unsigned long clip_rise_in_eax(unsigned long value);
#pragma aux clip_rise_in_eax = parm [eax] value [eax] modify exact [];
extern int distance_copy_in_ecx(void);
#pragma aux distance_copy_in_ecx = value [ecx] modify exact [];

static void line_inter(short *x, short *y, int other_x, int other_y, int edge)
{
    volatile struct {
        int original_x, doubled_rise, endpoint_y;
    } endpoint;
    int distance, y_target, rounded, result_y;

    endpoint.endpoint_y = other_y;
    distance = abs(in_eax(low_word_in_ax(in_ebx(other_x))) - in_ebx(*x));
    y_target = in_edx((short)endpoint.endpoint_y);
    /* Keep a second copy for IDIV across the rounding bias. */
    distance_in_ebx(distance);
    distance_in_ecx(distance);
    endpoint.doubled_rise = (int)clip_rise_in_eax(
        ((unsigned long)y_target - (unsigned long)(int)*y) * 2UL);
    endpoint.original_x = (int)*x;
    rounded = abs((short)edge - endpoint.original_x) * endpoint.doubled_rise;
    /* Bias by half the denominator before the signed division. */
    if (rounded > 0)
        rounded += distance;
    else
        rounded -= distance;
    rounded = in_ebx(rounded / (distance_copy_in_ecx() * 2));
    result_y = *y + rounded;
    *y = (short)in_eax(result_y);
    *x = (short)in_eax(edge);
}

extern int test_in_edx(int);
#pragma aux test_in_edx = parm nomemory [edx] value [edx] modify exact nomemory [];
extern int test_in_eax(int);
#pragma aux test_in_eax = parm nomemory [eax] value [eax] modify exact nomemory [];

short _L0LineClip(short *x1, short *y1, short *x2, short *y2)
{
    Byte first, second;

    first = _L1OutCode(*x1, *y1);
    second = _L1OutCode(*x2, *y2);
    for (;;) {
        if (test_in_edx(first) & test_in_eax(second))
            break;
        if (first == second)
            break;
        if (!first) {
            if (second & 1)
                line_inter(y2, x2, *y1, *x1, _ConfigBuffer.top);
            else if (second & 2)
                line_inter(y2, x2, *y1, *x1, _ConfigBuffer.bottom);
            else if (second & 4)
                line_inter(x2, y2, *x1, *y1, _ConfigBuffer.right);
            else if (second & 8)
                line_inter(x2, y2, *x1, *y1, _ConfigBuffer.left);
            second = _L1OutCode(*x2, *y2);
        } else {
            if (first & 1)
                line_inter(y1, x1, *y2, *x2, _ConfigBuffer.top);
            else if (first & 2)
                line_inter(y1, x1, *y2, *x2, _ConfigBuffer.bottom);
            else if (first & 4)
                line_inter(x1, y1, *x2, *y2, _ConfigBuffer.right);
            else if (first & 8)
                line_inter(x1, y1, *x2, *y2, _ConfigBuffer.left);
            first = _L1OutCode(*x1, *y1);
        }
    }
    return second & (unsigned short)first;
}

#pragma aux block_inter parm [edx] [ebx] [eax];
static void block_inter(short *y, unsigned bits, short *x)
{
    if (bits & 1)
        *y = _ConfigBuffer.top;
    else if (bits & 2)
        *y = _ConfigBuffer.bottom;
    else if (bits & 4)
        *x = _ConfigBuffer.right;
    else if (bits & 8)
        *x = _ConfigBuffer.left;
}

/* Block clipping keeps the second x pointer in EDI. The byte comparison
 * leaves the first outcode in AL on the path that needs an intersection. */
extern short *axis_x_in_eax(short *x);
#pragma aux axis_x_in_eax = parm [eax] value [eax] modify exact [];
extern void second_x_in_edi(short *pointer);
#pragma aux second_x_in_edi = parm [edi] modify exact [];
extern short *axis_second_pointer(void);
#pragma aux axis_second_pointer = value [edi] modify exact [];
extern unsigned int second_outcode_in_ebx(unsigned int outcode);
#pragma aux second_outcode_in_ebx = parm [ebx] value [ebx] modify exact [];
extern Byte axis_first_outcode_in_al(void);
#pragma aux axis_first_outcode_in_al = value [al] modify exact [];

short _L0BlockClip(short *first_x, short *first_y, short *second_x, short *second_y)
{
    volatile struct {
        unsigned int first_bits;
        Byte first, first_padding[3];
        Byte second, second_padding[3];
    } clip;
    unsigned int start_code, end_code;

    second_x_in_edi(second_x);

    clip.first = _L1OutCode(test_in_eax(*first_x), *first_y);
    clip.second = _L1OutCode(*second_x, *second_y);
compare_outcodes:
    start_code = test_in_eax(clip.first);
    end_code = second_outcode_in_ebx(clip.second);
    clip.first_bits = start_code;
    if ((end_code & start_code) || clip.first == clip.second)
        goto result;
    if (!axis_first_outcode_in_al()) {
        block_inter(second_y, end_code, axis_second_pointer());
        clip.second = _L1OutCode(*axis_second_pointer(), *second_y);
        goto compare_outcodes;
    }
    block_inter(first_y, clip.first_bits, axis_x_in_eax(first_x));
    clip.first = _L1OutCode(test_in_eax(*first_x), *first_y);
    goto compare_outcodes;
result:
    /* WCC386 shares the final AND and epilogue with _L0LineClip. */
    return clip.second & (unsigned short)clip.first;
}
