/* The pinned 32-bit compiler preserves bits in unsigned-to-signed conversion. */
typedef char lot7p_signed_word_model[
    (sizeof(long) == 4 && sizeof(unsigned long) == 4 &&
     (long)0x80000000UL == (-2147483647L - 1L)) ? 1 : -1];
/* Valid base 2..36; caller supplies capacity including sign and NUL. */
char *SIGNED_TO_STRING(unsigned long value, char *destination, unsigned int base)
{
    char *result = destination;
    if (base == 10 && (long)value < 0) {
        value = 0UL - value;
        *destination++ = '-';
    }
    UNSIGNED_TO_STRING(value, destination, base);
    return result;
}
