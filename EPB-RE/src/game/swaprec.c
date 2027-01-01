/* Update-only record exchange. The size agrees with a Build sprite,
 * but the control has no direct callers to confirm the field types.
 * Keep all 44 bytes, including the caller's copy of the first record. */
struct SwapRecord {
    unsigned char bytes[44];
};

void swap_records(struct SwapRecord *first, struct SwapRecord *second, struct SwapRecord *scratch)
{
    *scratch = *first;
    *first = *second;
    *second = *scratch;
}
