extern int lot7p_runtime_zero_result(void);

/* Default hook in the runtime math table. An application can replace
   it with a handler that updates the result and returns a nonzero value. */
struct math_error;
int lot7p_runtime_zero_forward(struct math_error *error)
{
    (void)error;
    return lot7p_runtime_zero_result();
}
