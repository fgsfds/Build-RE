#ifndef LOT7P_FLOATFMT_H
#define LOT7P_FLOATFMT_H

/* The field writer passes the final five arguments in DOS stack slots.
   Precision and position are signed. Only the low byte selects the style. */
void lot7p_float_to_text(char *, const double *, int, char, int, int, int, char, char);
int lot7p_format_exponent(char *, int, int, int);
char *lot7p_format_mantissa(char *, const char *, int, int);
void *lot7p_fill_bytes(void *, int, unsigned);

#endif
