/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
#ifndef RUNTIME_MATH_ERROR_H
#define RUNTIME_MATH_ERROR_H

typedef struct {
    int type;
    const char *name;
    double arg1, arg2, retval;
} MathException;

typedef char check_exception_size[sizeof(MathException) == 32 ? 1 : -1];

typedef int (*MathHandler)(MathException *);

enum {
    MATH_DOMAIN = 1, MATH_SINGULARITY, MATH_OVERFLOW, MATH_UNDERFLOW,
    MATH_TOTAL_LOSS, MATH_PARTIAL_LOSS
};

/* The low five bits select the function. The result selector and
   exception flags are independent. */
#define FUNCTION_MASK    0x001f
#define FUNCTION_ACOSH   8
#define REPORT_DOMAIN    0x0040
#define REPORT_SINGULAR  0x0080
#define REPORT_OVERFLOW  0x0100
#define REPORT_PARTIAL   0x0200
#define REPORT_TOTAL     0x0400
#define REPORT_UNDERFLOW 0x0800
#define NEGATIVE_HUGE    0x1000
#define RETURN_ZERO      0x2000
#define RETURN_ONE       0x4000
#define POSITIVE_HUGE    0x8000

extern double __math1err(unsigned, double *);
extern double _matherr(MathException *);
extern double __math2err(unsigned, double *, double *);

#endif
