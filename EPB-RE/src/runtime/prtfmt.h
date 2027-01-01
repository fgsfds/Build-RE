#ifndef EPB_CRT_PRTFMT_H
#define EPB_CRT_PRTFMT_H

/* Prefix shared by the floating converter and trailing-zero pass. */
typedef struct Format {
    unsigned char prefix[8];
    int precision, count;
    unsigned char reserved[4];
    unsigned char flags, conversion, fill;
} Format;

void trim_fraction(char *, const Format *);
char __far *print_converter(char *, char **, Format *);

#endif
