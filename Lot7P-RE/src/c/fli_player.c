#include "stream.h"
#include "voiceio.h"

/* The two releases share the player and the decoder. The update also
   checks for keyboard input before and after each delayed frame. */
#pragma pack(1)
struct fli_header {
    unsigned long bytes;
    unsigned short magic;
    short frames;
    short width, height, depth, flags;
    short delay;
    unsigned char reserved[110];
};
#pragma pack()
typedef char header_size[sizeof(struct fli_header) == 128 ? 1 : -1];

extern const char lot7p_read_binary[];
extern unsigned char *lot7p_fli_framebuffer;
extern struct stream *lot7p_open_stream(const char *, const char *);
extern int lot7p_close_stream(struct stream *);
extern unsigned long lot7p_read_stream_items(unsigned char *, unsigned long,
                                             unsigned long, struct stream *);
extern int lot7p_seek_stream(struct stream *, unsigned long, int);
extern unsigned long lot7p_tell_stream(struct stream *);
extern int lot7p_read_fli_frame(struct stream *, unsigned char *);
extern void lot7p_delay_milliseconds_thunk(unsigned);
extern int lot7p_console_input_available(void);

/* The original keeps two copies of the stream and leaves it open when
   the magic does not match. The frame reader returns zero or exits. */
int lot7p_play_fli(const char *filename, int delay, int first)
{
    struct fli_header header;
    struct stream *stream, *movie;
    short result, frame;
    unsigned long position;

    movie = stream = lot7p_open_stream(filename, lot7p_read_binary);
    if (!stream)
        return 0x51;
    if (lot7p_read_stream_items((unsigned char *)&header, 1, sizeof(header), stream)
            != sizeof(header)) {
        lot7p_close_stream(stream);
        return 0x53;
    }
    if (header.magic != 0xaf11)
        return 0x40;

    result = lot7p_read_fli_frame(stream, lot7p_fli_framebuffer);
    if (result >= 0) {
        lot7p_seek_stream(stream, 0, 1);
        position = lot7p_tell_stream(stream);
    }
    if (delay < 0)
        delay = header.delay;
    lot7p_seek_stream(movie, position, 0);
    for (frame = first; frame < header.frames; ++frame) {
#ifdef LOT7P_UPDATE
        if (lot7p_console_input_available()) {
            lot7p_close_stream(movie);
            return result;
        }
#endif
        lot7p_delay_milliseconds_thunk(delay);
        result = lot7p_read_fli_frame(movie, lot7p_fli_framebuffer);
#ifdef LOT7P_UPDATE
        if (lot7p_console_input_available()) {
            lot7p_close_stream(movie);
            return result;
        }
#endif
    }
    lot7p_close_stream(movie);
    return 0;
}

#pragma pack(1)
struct fli_frame {
    unsigned long bytes;
    unsigned short magic;
    short chunks;
    unsigned char reserved[8];
};
#pragma pack()
typedef char frame_size[sizeof(struct fli_frame) == 16 ? 1 : -1];

extern void *lot7p_allocate_memory(unsigned);
#pragma aux lot7p_allocate_memory parm [eax] value [eax] modify exact [eax]
extern void lot7p_release_memory(void *);
#pragma aux lot7p_release_memory parm [eax] modify exact [eax]
extern void lot7p_exit(int);
#pragma aux lot7p_exit aborts parm [eax] modify exact [eax edx]
extern void lot7p_dispatch_fli_chunks(unsigned char *, struct fli_frame *, unsigned char *, int);

/* Watcom reloads the checked pointer from ESI for the second read. */
extern void after_allocation(void);
#pragma aux after_allocation = modify exact [eax]

int lot7p_read_fli_frame(struct stream *stream, unsigned char *framebuffer)
{
    struct {
        struct fli_frame header;
        int palette;
    } frame;
    unsigned char *chunks;

    frame.palette = 1;
    if (lot7p_read_stream_items((unsigned char *)&frame.header, 1,
                                sizeof(frame.header), stream) != sizeof(frame.header)) {
read_failed:
        lot7p_exit(1);
    }
    if (frame.header.magic != 0xf1fa)
        goto read_failed;

    frame.header.bytes -= sizeof(frame.header);
    if (frame.header.bytes) {
        chunks = lot7p_allocate_memory(frame.header.bytes);
        if (!chunks)
            goto read_failed;
        after_allocation();
        if (lot7p_read_stream_items(chunks, 1, frame.header.bytes, stream) != frame.header.bytes)
            goto read_failed;
        lot7p_dispatch_fli_chunks(framebuffer, &frame.header, chunks, (short)frame.palette);
        lot7p_release_memory(chunks);
    }
    return 0;
}

#pragma pack(1)
struct fli_chunk {
    unsigned long bytes;
    unsigned short type;
};
#pragma pack()
typedef char chunk_size[sizeof(struct fli_chunk) == 6 ? 1 : -1];

extern void lot7p_upload_fli_palette(const unsigned char *);
extern void lot7p_decode_fli_delta(const unsigned char *, unsigned char *);
extern void lot7p_decode_fli_byte_runs(const unsigned char *, unsigned char *, int);
extern void *lot7p_copy_bytes(void *, const void *, unsigned);

void lot7p_dispatch_fli_chunks(unsigned char *output, struct fli_frame *frame,
                               unsigned char *next, int palette)
{
    short i;
    struct fli_chunk *chunk;
    unsigned char *data;

    for (i = 0; i < frame->chunks; ++i) {
        chunk = (struct fli_chunk *)next;
        data = next + sizeof(*chunk);
        next += chunk->bytes;
        switch (chunk->type) {
        case 11:
            if (palette)
                lot7p_upload_fli_palette(data);
            break;
        case 12:
            lot7p_decode_fli_delta(data, output);
            break;
        case 15:
            lot7p_decode_fli_byte_runs(data, output, 200);
            break;
        case 16:
            /* The original subtracts four from the length even though
               the pixel pointer skips all six bytes of the header. */
            lot7p_copy_bytes(output, data, chunk->bytes - 4);
            break;
        }
    }
}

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

/* Register constraints retain the starting row in EAX and the literal
   source in EDX. Both identities emit no instructions. */
extern long skip_rows(long);
#pragma aux skip_rows = parm nomemory [eax] value [eax] modify exact nomemory []
extern const unsigned char *literal_source(const unsigned char *);
#pragma aux literal_source = parm nomemory [edx] value [edx] modify exact nomemory []

/* FLI line-compressed delta. Coordinates start after the unchanged rows.
   Control 128 leaves the cursor pointing at the control byte. */
void lot7p_decode_fli_delta(const unsigned char *data, unsigned char *output)
{
    long source, target, row;
    short lines, packet_count, control, line;
    /* Keep the packet index in its original stack slot for the signed comparison. */
    volatile short packet;
    short i;

    target = data[1] << 8;
    target = skip_rows(target + data[0]) * 320;
    row = target;
    lines = (data[3] << 8) + data[2];
    line = 0;
    source = 4;
    for (; line < lines; ++line) {
        packet_count = data[source];
        ++source;
        if (packet_count > 0) {
            for (packet = 0; packet < packet_count; ++packet) {
                target += data[source];
                ++source;
                control = data[source];
                if (control < 128) {
                    ++source;
                    for (i = 0; i < control; ++i)
                        (output + target)[i] = literal_source(data + source)[i];
                    target += control;
                    source += control;
                }
                if (control > 128) {
                    ++source;
                    for (i = 0; i < 256 - control; ++i)
                        (output + target)[i] = data[source];
                    target += 256 - control;
                    ++source;
                }
            }
        }
        row += 320;
        target = row;
    }
}

/* The FLI palette chunk begins with four bytes of packet information.
   This player always writes a complete 256-color palette. */
void lot7p_upload_fli_palette(const unsigned char *chunk)
{
    unsigned i;

    lot7p_write_port_byte(0x3c8, 0);
    i = 0;
    do {
        lot7p_write_port_byte(0x3c9, chunk[4 + i * 3]);
        lot7p_write_port_byte(0x3c9, chunk[5 + i * 3]);
        lot7p_write_port_byte(0x3c9, chunk[6 + i * 3]);
    } while (++i < 256);
    /* Reset the attribute flip-flop, clear overscan and enable display. */
    lot7p_read_port_byte(0x3da);
    lot7p_write_port_byte(0x3c0, 0x11);
    lot7p_write_port_byte(0x3c0, 0);
    lot7p_write_port_byte(0x3c0, 0x20);
}
