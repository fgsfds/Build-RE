#ifndef RUNTIME_DOUBLE_H
#define RUNTIME_DOUBLE_H

/* Little-endian binary64. The high word holds the sign, the exponent
   and the four most significant fraction bits. */
typedef union {
    double value;
    unsigned short word[4];
} Real;

#define REAL_SIGN     0x8000
#define REAL_EXPONENT 0x7ff0
#define REAL_FRACTION 0x000f

#endif
