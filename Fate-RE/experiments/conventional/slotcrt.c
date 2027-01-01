/* One CLIB3R member per compilation. Keep each name directive after
 * the included sources so their register contracts remain in force. */
#if defined(RT_FOPEN)
#include "rtstream.h"

static RuntimeStream *__doopen(const char *, const char *, int, RuntimeStream *);
static RuntimeStream *close_file(RuntimeStream *);

#include "openflag.c"
#include "rtdoopen.c"
#include "rtclose.c"
#pragma aux default_file_mode "__fmode";
#pragma aux recycle_stream "__freefp_";
#pragma aux detect_terminal "__chktty_";
#pragma aux allocate_stream "__allocfp_";
#pragma aux open_streams "___OpenStreams";
#pragma aux recycled_streams "___ClosedStreams";
#pragma aux set_errno "__set_errno_";
#elif defined(RT_FREAD)
#include "rtfread.c"
#pragma aux fill_buffer "__fill_buffer_";
#pragma aux read_descriptor_raw "__qread_";
#pragma aux allocate_stream_buffer "__ioalloc_";
#pragma aux set_errno "__set_errno_";
#elif defined(RT_FWRITE)
#include "rtfwrite.c"
#pragma aux flush_stream "__flush_";
#pragma aux allocate_stream_buffer "__ioalloc_";
#pragma aux set_errno "__set_errno_";
#elif defined(RT_FSEEK)
#include "rtstream.h"
static int seek_within_buffer(long, RuntimeStream *);
#include "rtfseek.c"
#pragma aux seek_within_buffer "__update_buffer_";
#pragma aux flush_stream "__flush_";
#pragma aux set_errno "__set_errno_";
#elif defined(RT_FGETC)
#include "rtfgetc.c"
#pragma aux refill_and_get_character "__filbuf_";
#pragma aux flush_matching_streams "__flushall_";
#pragma aux read_console_character "getche_";
#pragma aux fill_buffer "__fill_buffer_";
#pragma aux read_descriptor_raw "__qread_";
#pragma aux allocate_stream_buffer "__ioalloc_";
#pragma aux set_errno "__set_errno_";
#elif defined(RT_QREAD)
#include "rawread.c"
#pragma aux read_descriptor_raw "__qread_";
#pragma aux set_dos_errno "__set_errno_dos_";
#elif defined(RT_GTCHE)
#include "conread.c"
#pragma aux pending_console_char "__cbyte";
#pragma aux read_console_character "getche_";
#elif defined(RT_TOLOWER)
#include "asciilow.c"

int _tolower(int ch)
{
    return tolower(ch);
}
#else
#error Select a slot stream member
#endif
