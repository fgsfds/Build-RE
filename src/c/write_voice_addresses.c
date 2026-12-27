#pragma pack(1)
struct gf1_voice {
    unsigned char header[2], flags;
    unsigned char state[55];
    unsigned long channel_bytes;
    unsigned char mode;
    /* The low two bytes are control state. The upper word is the
       signed index of the paired voice. */
    long control_and_partner;
    unsigned char tail[154];
};
#pragma pack()
typedef char voice_size[sizeof(struct gf1_voice) == 221 ? 1 : -1];

extern struct gf1_voice lot7p_voice_records[32];
extern void lot7p_gf1_set_address(int, unsigned long, int, int);

void lot7p_write_voice_addresses(int voice, unsigned long address, int low, int high)
{
    struct gf1_voice *v = &lot7p_voice_records[voice];
    unsigned long step;

    lot7p_gf1_set_address(voice, address, low, high);
    /* A paired 16-bit channel uses word addresses. */
    if (v->flags & 8) {
        if (v->flags & 1)
            step = v->channel_bytes;
        else
            step = v->channel_bytes >> 1;
        lot7p_gf1_set_address(v->control_and_partner >> 16, address + step, low, high);
    }
}
