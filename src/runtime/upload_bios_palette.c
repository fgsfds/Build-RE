/* The empty pragmas bind the loop's live registers across the DOS buffer
 * calls. FS holds the selector, ECX advances through 32-bit colors and
 * SI keeps the signed count used by the loop and the interrupt. */
extern void set_palette_source(const unsigned long *p);
#pragma aux set_palette_source = "" parm [ecx] modify exact [];
extern void keep_palette_count(int n);
#pragma aux keep_palette_count = "" parm [esi] modify exact [];
extern int count_in_eax(int n);
#pragma aux count_in_eax = "" parm [eax] value [eax] modify exact [];
extern const unsigned long *palette_source(void);
#pragma aux palette_source = "" value [ecx] modify exact [];
extern unsigned long rgb_in_edx(unsigned long rgb);
#pragma aux rgb_in_edx = "" parm [edx] value [edx] modify exact [];
extern unsigned long in_ebx(unsigned long value);
#pragma aux in_ebx = "" parm [ebx] value [ebx] modify exact [];
extern unsigned char blue_in_bl(unsigned char v);
#pragma aux blue_in_bl = "" parm [bl] value [bl] modify exact [];
extern unsigned char green_in_dh(unsigned char v);
#pragma aux green_in_dh = "" parm [dh] value [dh] modify exact [];
extern short saved_palette_upload_count(void);
#pragma aux saved_palette_upload_count = value [si] modify exact [];
extern unsigned char red_in_dl(void);
#pragma aux red_in_dl = value [dl] modify exact [];
extern short palette_upload_first_index(void);
#pragma aux palette_upload_first_index = value [di] modify exact [];
#pragma pack(push,1)
struct graphics_dos_buffer {
    short segment;
    unsigned char __far *pixels;
};
#pragma pack(pop)
extern int allocate_graphics_dos_buffer(int bytes, struct graphics_dos_buffer *buffer);
#pragma aux allocate_graphics_dos_buffer modify exact [eax edx];
extern void free_graphics_dos_buffer(const struct graphics_dos_buffer *buffer);
#pragma aux free_graphics_dos_buffer modify exact [eax edx];
extern int call_graphics_real_mode_interrupt(int interrupt_number, short ax, short bx,
                                             short cx, short dx, int es, short di);
#pragma aux call_graphics_real_mode_interrupt modify exact [eax edx ebx ecx];

/* Bind the two halves of the far pointer and start the index at zero. */
extern unsigned long upload_buffer_offset(unsigned char __far *buffer, unsigned first);
#pragma aux upload_buffer_offset = "" parm [fs eax] [edi] value [eax] modify exact [fs edi];
/* The palette buffer remains in FS. Watcom uses ES for the three stores. */
extern unsigned char __far *color_address(unsigned long offset);
#pragma aux color_address = parm [eax] value [fs eax] modify exact [fs];

extern short palette_upload_index_in_di(short index);
#pragma aux palette_upload_index_in_di = "" parm [di] value [di] modify exact [];
extern int palette_upload_success(int success);
#pragma aux palette_upload_success = "" parm [eax] value [eax] modify exact [];

int upload_bios_palette(const unsigned long *colors, int count)
{
    struct graphics_dos_buffer buffer;
    volatile struct {
        unsigned long component;
        unsigned long base;
    } palette_frame;
    short i;
    unsigned char __far *destination;
    unsigned long green;
    unsigned long color;
    int n;
    int allocated;

    set_palette_source(colors);
    keep_palette_count(count);
    n = count_in_eax((short)count);
    allocated = allocate_graphics_dos_buffer(n * 3, &buffer);
    if (!(short)allocated)
        return allocated;

    palette_frame.base = upload_buffer_offset(buffer.pixels, 0);
    for (i = palette_upload_first_index(); i < saved_palette_upload_count();
         i = palette_upload_index_in_di(i + 1)) {
        /* The BIOS expects packed RGB triples. The low byte stays in DL
         * while the blue and green bytes pass through the frame slot. */
        color = rgb_in_edx(*palette_source());
        palette_frame.component = (color & 0xff0000UL) >> 16;
        destination = color_address(i * 3) + palette_frame.base;
        destination[2] = blue_in_bl(palette_frame.component);
        green = in_ebx((unsigned short)(in_ebx(color) & 0xff00UL) >> 8);
        set_palette_source(palette_source() + 1);
        palette_frame.component = green;
        destination[0] = red_in_dl();
        destination[1] = green_in_dh(palette_frame.component);
    }
    call_graphics_real_mode_interrupt(0x10, 0x1012, 0, saved_palette_upload_count(),
                                     0, buffer.segment, 0);
    free_graphics_dos_buffer(&buffer);
    return palette_upload_success(1);
}

extern unsigned char dos_extender_type;

#pragma pack(push,1)
struct dpmi_registers {
    unsigned long edi, esi, ebp, reserved, ebx, edx, ecx, eax;
    unsigned short flags, es, ds, fs, gs, ip, cs, sp, ss;
};
struct dos_interrupt_registers {
    short interrupt_number, reserved1, es, ds, reserved2;
    int eax, edx;
};
#pragma pack(pop)

extern void clear_interrupt_frame(int value, unsigned bytes, void *buffer);
#pragma aux clear_interrupt_frame "memset_" parm [edx] [ebx] [eax] modify exact [eax edx ebx];
/* The frame lives in the flat data segment. Carry the sign-extended
 * register value as the offset of a DS:EAX pair. Passing that pair in
 * ES:EAX (DPMI) or FS:EAX (DOS/4G) selects the frame segment and leaves
 * the value in EAX for the next store. The offset is never dereferenced. */
extern int point_es_at_data(void __far *);
#pragma aux point_es_at_data = parm [es eax] value [eax] modify exact [es];
extern void __far *data_register_pair(int);
#pragma aux data_register_pair = parm [eax] value [ds eax] modify exact [];
extern int point_fs_at_data(void __far *);
#pragma aux point_fs_at_data = parm [fs eax] value [eax] modify exact [fs];
extern void simulate_dpmi_interrupt(unsigned request, struct dpmi_registers *registers);
#pragma aux simulate_dpmi_interrupt = "int 31h" parm [eax] [edi] modify exact [eax ebx ecx edx];
/* DOS/4G uses the frame in FS. Change DS only for the call, keeping
 * the frame pointer and the other parameters in registers. */
extern unsigned incoming_eax(void);
#pragma aux incoming_eax = value [eax] modify exact [];
extern void select_dos_frame(struct dos_interrupt_registers *, int, int, int);
#pragma aux select_dos_frame = "push ds" "push fs" "pop ds" parm [edx] [ebx] [ecx] [edi] modify exact [eax];
extern int simulate_dos_interrupt(unsigned request);
#pragma aux simulate_dos_interrupt = "int 21h" "pop ds" parm [eax] value [eax] modify exact [eax ebx ecx edx];

/* DPMI function 0300h reads the interrupt number in BL and flags in BH. */
extern void load_dpmi_vector(unsigned char vector);
#pragma aux load_dpmi_vector = "" parm [bl] modify exact [];
extern int prepare_dpmi_flags(int data, unsigned char flags);
#pragma aux prepare_dpmi_flags = "" parm [eax] [bh] value [eax] modify exact [ebx];
extern void no_dpmi_stack_copy(int zero);
#pragma aux no_dpmi_stack_copy = "" parm [ecx] modify exact [];
extern int interrupt_result_in_eax(int result);
#pragma aux interrupt_result_in_eax = "" parm [eax] value [eax] modify exact [];

extern struct dpmi_registers *dpmi_frame_and_segment(struct dpmi_registers *frame, int segment);
#pragma aux dpmi_frame_and_segment = "" parm [edi] [eax] value [edi] modify exact [];
extern unsigned short dpmi_segment_in_ax(void);
#pragma aux dpmi_segment_in_ax = value [ax] modify exact [];
extern int retain_dpmi_base(int base);
#pragma aux retain_dpmi_base = "" parm [eax] value [eax] modify exact [];
/* clear_interrupt_frame preserves CX. The DOS/4G path sign-extends
 * that word in ECX before loading the frame pointer into EDX. */
extern short frame_count(void);
#pragma aux frame_count = value [cx] modify exact [];
extern int count_in_ecx(int);
#pragma aux count_in_ecx = parm [ecx] value [ecx] modify exact [];
extern struct dos_interrupt_registers *frame_in_edx(struct dos_interrupt_registers *);
#pragma aux frame_in_edx = parm [edx] value [edx] modify exact [];

int call_graphics_real_mode_interrupt(int interrupt_number, short ax, short bx,
                                      short cx, short dx, int es, short di)
{
    struct dpmi_registers dpmi;
    struct dos_interrupt_registers dos;
    struct dpmi_registers *frame;
    union { unsigned value; unsigned short ax; } request;
    int destination, data_register, base_register;
    int result, count;
    struct dos_interrupt_registers *dos_address;

    if (dos_extender_type == 1) {
        clear_interrupt_frame(0, sizeof(dpmi), &dpmi);
        /* Keep the frame writes ordered around the interrupt register loads. */
        *(volatile unsigned long *)&dpmi.eax = ax;
        base_register = retain_dpmi_base(bx);
        load_dpmi_vector(interrupt_number);
        dpmi.ebx = base_register;
        dpmi.ecx = point_es_at_data(data_register_pair(cx));
        data_register = prepare_dpmi_flags(dx, 0);
        dpmi.edx = data_register;
        frame = dpmi_frame_and_segment(&dpmi, es);
        *(volatile unsigned short *)&dpmi.es = dpmi_segment_in_ax();
        destination = retain_dpmi_base(di);
        no_dpmi_stack_copy(0);
        dpmi.edi = destination;
        request.value = destination;
        request.ax = 0x300;
        simulate_dpmi_interrupt(request.value, frame);
        return interrupt_result_in_eax(dpmi.eax);
    }
    clear_interrupt_frame(0, sizeof(dos), &dos);
    count = count_in_ecx(frame_count());
    dos.interrupt_number = interrupt_number;
    dos_address = frame_in_edx(&dos);
    dos.eax = point_fs_at_data(data_register_pair(ax));
    dos.edx = dx;
    dos.es = es;
    select_dos_frame(dos_address, bx, count, di);
    /* Service selection writes only the low word of the accumulator. */
    request.value = incoming_eax();
    request.ax = 0x2511;
    result = simulate_dos_interrupt(request.value);
    return interrupt_result_in_eax(result);
}
