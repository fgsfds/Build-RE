/* Adapted from the Gravis OS module in Deer-RE. See LICENSES/README.md. */
extern volatile unsigned short lot7p_patch_file_error;
extern unsigned lot7p_dos_read(int, void __far *, unsigned, volatile unsigned *);

unsigned lot7p_patch_file_read(int handle, char *buffer, unsigned size)
{
    /* Watcom DOS 3Fh takes a far buffer and a stack result pointer.
       The service writes the byte count only on success. Preserve the
       original stack read even on error, when the count is unspecified. */
    volatile unsigned count;

    lot7p_patch_file_error = lot7p_dos_read(handle, buffer, (unsigned short)size, &count);
    return count;
}
