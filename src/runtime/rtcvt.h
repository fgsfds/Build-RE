#ifndef EPB_CRT_CVT_H
#define EPB_CRT_CVT_H

/* Little-endian 64-bit integer passed to _Scale and __Bin2String. */
typedef struct {
    short word[4];
} BigInt;
typedef char BigIntWidthCheck[sizeof(BigInt) == 8 ? 1 : -1];

extern int __Nan_Inf(double, char *);
extern int _Scale(int, double, int, BigInt *);
extern double _Scale10V(double, int);

#endif
