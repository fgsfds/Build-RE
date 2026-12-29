#include "stream.h"

#pragma pack(1)
struct fli_frame {
    unsigned long bytes;
    unsigned short magic;
    short chunks;
    unsigned char reserved[8];
};
#pragma pack()
typedef char frame_size[sizeof(struct fli_frame) == 16 ? 1 : -1];

extern unsigned long lot7p_read_stream_items(unsigned char *, unsigned long,
                                             unsigned long, struct stream *);
#pragma aux lot7p_read_stream_items parm [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern void *lot7p_allocate_memory(unsigned);
#pragma aux lot7p_allocate_memory parm [eax] value [eax] modify exact [eax]
extern void lot7p_release_memory(void *);
#pragma aux lot7p_release_memory parm [eax] modify exact [eax]
extern void lot7p_exit(int);
#pragma aux lot7p_exit aborts parm [eax] modify exact [eax edx]
extern void lot7p_dispatch_fli_chunks(unsigned char *, struct fli_frame *, unsigned char *, int);
#pragma aux lot7p_dispatch_fli_chunks parm [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]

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
