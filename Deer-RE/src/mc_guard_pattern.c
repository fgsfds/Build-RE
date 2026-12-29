/* MemCheck keeps the four little-endian guard words with the code.
 * The two-byte fast path compares only the first half of a word. */
#pragma data_seg("MCPAT", "CODE")
unsigned short mc_guard_pattern[8] = {
    0xdfea, 0xaeaf, 0xdfea, 0xaeaf,
    0xdfea, 0xaeaf, 0xdfea, 0xaeaf
};
