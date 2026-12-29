/* Restored from the pinned MemCheck diagnostic instructions; see docs/RDH.md. */
#include "MCOPT.H"
#include "MCTEXT.H"

typedef char options_size_check[sizeof(struct mc_options_block) == 56 ? 1 : -1];

void mc_write_bytes(void *, const void *, unsigned);
#pragma aux mc_write_bytes modify exact [eax edx ebx]
void mc_wait_tick(void);
#pragma aux mc_wait_tick modify exact [eax]

/* The cdecl caller drops its three arguments before widening AX. */
int options_status(int);
#pragma aux options_status = parm [eax] value [eax] modify exact [];

int mc_load_options_file(const char *filename, void *options)
{
    struct mc_options_block block;
    int status = (short)options_status(mc_read_options_block(filename, &block, sizeof(block)));

    if (!status) {
        /* A bad signature reports the problem but preserves the read status. */
        if (block.magic != 0x10f23bc4) {
            mc_runtime_label(mc_text_options_line, mc_text_invalid_options);
            mc_wait_tick();
        } else
            mc_write_bytes(options, block.options, sizeof(block.options));
    }
    return status;
}
