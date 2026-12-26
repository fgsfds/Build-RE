#ifndef LOT7P_MATHERR_H
#define LOT7P_MATHERR_H

/* Watcom 9.01 x87 error record. The low five bits select a one-based
   function name. The remaining flags select the error type and result. */
struct math_error {
    int type;
    const char *name;
    double arg1, arg2, result;
};

typedef int (*lot7p_error_handler)(struct math_error *);
extern lot7p_error_handler lot7p_math_handler;

enum { DOMAIN = 1, SINGULAR, OVERFLOW, UNDERFLOW, TOTAL_LOSS, PARTIAL_LOSS };

#define FUNCTION_MASK 0x1f
#define DOMAIN_ERROR  0x0040
#define SINGULARITY   0x0080
#define RANGE_OVER    0x0100
#define LOSS_PARTIAL  0x0200
#define LOSS_TOTAL    0x0400
#define RANGE_UNDER   0x0800
#define NEGATIVE_HUGE 0x1000
#define RETURN_ZERO   0x2000
#define RETURN_ONE    0x4000
#define POSITIVE_HUGE 0x8000

double lot7p_math_error_callback(struct math_error *);
double lot7p_math1_error(unsigned, double *);
double lot7p_math2_error(unsigned, double *, double *);

#ifdef LOT7P_STACK_ENTRY
#pragma aux lot7p_math1_error parm [eax] [edx] value [8087] modify exact [eax edx]
#pragma aux lot7p_math2_error parm [eax] [edx] [ebx] value [8087] modify exact [eax edx ebx]
#endif

typedef char lot7p_math_error_size[
    sizeof(double) == 8 && sizeof(struct math_error) == 32 ? 1 : -1];

#endif
