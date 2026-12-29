/* The initializer stores 256 zero-extended CRC values. In this routine
   a nonpositive signed length consumes no bytes. The checksum is kept
   in EDX and the high byte used for table lookup in EBX. */
int initial_sum(int);
#pragma aux initial_sum = parm [edx] value [edx] modify exact []
unsigned table_byte(unsigned);
#pragma aux table_byte = parm [ebx] value [ebx] modify exact []
extern unsigned long lot7p_packet_checksum_table[256];
int lot7p_packet_checksum(const unsigned char *bytes, short length)
{
    int checksum = initial_sum(0);
    int index;
    unsigned slot;

    for (index = 0; index < length; ++index) {
        slot = table_byte((checksum >> 8) & 0xffff) ^ bytes[index];
        checksum = (checksum << 8) & 0xffff;
        checksum ^= lot7p_packet_checksum_table[slot];
    }
    return checksum & 0xffff;
}
