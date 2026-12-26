#include "stream.h"

void lot7p_allocate_stream_buffer(struct stream *);
int lot7p_flush_stream(struct stream *);
int lot7p_write_text_byte(int, struct stream *);

int lot7p_put_string(const char *text, struct stream *stream)
{
    int saved, result, c;

    if (!stream->buffer)
        lot7p_allocate_stream_buffer(stream);
    /* Temporarily line-buffer an unbuffered stream. Restore its flags
       on every path, including write failure. */
    saved = 0;
    if (stream->flags & 0x400) {
        stream->flags &= ~0x400;
        saved = 1;
        stream->flags |= 0x200;
    }
    result = 0;
    while ((c = *text++) != 0) {
        if (lot7p_write_text_byte(c, stream) == -1) {
            result = -1;
            break;
        }
    }
    if (saved) {
        stream->flags &= ~0x200;
        stream->flags |= 0x400;
        if (!result)
            result = lot7p_flush_stream(stream);
    }
    return result;
}
