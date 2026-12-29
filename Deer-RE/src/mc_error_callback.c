int __cdecl mc_trace_error(const char *);

int __cdecl mc_error_callback(const char *message)
{
    return mc_trace_error(message);
}
