/* Segment ABI adapted from Fate-RE and Deer-RE (src/runtime/segread.c).
   The selector loads are MOV EAX,Sreg. MOV AX,Sreg adds an unwanted prefix. */
struct lot7p_segments {
    unsigned short es, cs, ss, ds, fs, gs;
};
typedef char segment_record_size[sizeof(struct lot7p_segments) == 12 ? 1 : -1];

unsigned short read_cs(void);
#pragma aux read_cs = 0x8c 0xc8 value [ax] modify exact [eax]
unsigned short read_ds(void);
#pragma aux read_ds = 0x8c 0xd8 value [ax] modify exact [eax]
unsigned short read_es(void);
#pragma aux read_es = 0x8c 0xc0 value [ax] modify exact [eax]
unsigned short read_ss(void);
#pragma aux read_ss = 0x8c 0xd0 value [ax] modify exact [eax]
unsigned short read_fs(void);
#pragma aux read_fs = 0x8c 0xe0 value [ax] modify exact [eax]
unsigned short read_gs(void);
#pragma aux read_gs = 0x8c 0xe8 value [ax] modify exact [eax]

void lot7p_save_segment_registers(struct lot7p_segments *out)
{
    out->cs = read_cs();
    out->ds = read_ds();
    out->es = read_es();
    out->ss = read_ss();
    out->fs = read_fs();
    out->gs = read_gs();
}
