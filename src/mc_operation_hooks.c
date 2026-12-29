#include "MCOPS.H"

runtime_callback mc_exception_noop;
runtime_callback *mc_begin_callback = mc_exception_noop;
runtime_callback *mc_end_callback = 0;
