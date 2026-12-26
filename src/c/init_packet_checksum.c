/* Build the 256-entry table for the packet checksum. The original jumps
   to the five-register return shared with the serial vector installer. */
extern unsigned long lot7p_packet_checksum_table[256];
extern void lot7p_return_five(void);
#pragma aux lot7p_return_five aborts modify exact []

void lot7p_init_packet_checksum(void)
{
    int value, input, bits, feedback, index, poly;

    index = 0;
    poly = 0x1021;
    do {
        input = index << 8;
        value = 0;
        bits = 8;
        do {
            feedback = (input ^ value) & 0x8000;
            value = (value << 1) & 0xffff;
            if (feedback > 0)
                value ^= poly;
            input = (input << 1) & 0xffff;
        } while (--bits >= 1);
        lot7p_packet_checksum_table[index] = (unsigned short)value;
    } while (++index < 256);
    lot7p_return_five();
}
