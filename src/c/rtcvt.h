/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
#ifndef RUNTIME_CVT_H
#define RUNTIME_CVT_H

/* Packed binary64 scale factors and the four-word integer used by
   __Rnd2Int, __CmpBigInt and __Bin2String. */
typedef struct {
    short exponent;
    double factor;
} PowerOfTen;

typedef struct {
    short word[4];
} BigInt;

typedef char check_power_size[sizeof(PowerOfTen) == 10 ? 1 : -1];
typedef char check_bigint_size[sizeof(BigInt) == 8 ? 1 : -1];

extern const PowerOfTen _BigPow10Table[];
extern int __Nan_Inf(double, char *);
extern int _Scale(int, double, int, BigInt *);
extern double _Scale10V(double, int);
extern char *__cvt(double, int, int *, int *, int, char *);
extern void _FtoS(char *, const double *, int, char, int, int, int, char, char);

#endif
