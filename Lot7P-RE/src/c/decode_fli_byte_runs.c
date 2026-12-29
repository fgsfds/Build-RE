/* The dispatcher requests 200 lines of 320 pixels. The packet count
   bounds each row. Control 128 consumes no bytes, even on the last packet. */
void lot7p_decode_fli_byte_runs(const unsigned char *data, unsigned char *output,
                                int line_count)
{
    long source = 0, target = 0;
    long line = 1;
    long packet_count;
    long packet, control, i;

    for (; line <= line_count; ++line) {
        packet_count = data[source];
        ++source;
        if (packet_count > 0) {
            for (packet = 0; packet < packet_count; ++packet) {
                control = data[source];
                if (control > 128) {
                    ++source;
                    for (i = 0; i < 256 - control; ++i)
                        (output + target)[i] = (data + source)[i];
                    target += 256 - control;
                    source += 256 - control;
                }
                if (control < 128) {
                    ++source;
                    for (i = 0; i < control; ++i)
                        (output + target)[i] = data[source];
                    target += control;
                    ++source;
                }
            }
        }
        target = line * 320;
    }
}
