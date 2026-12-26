extern const char mc_line_format[];
int __cdecl printf(const char *, ...);

int __cdecl mc_print_line(const char *message)
{
    return printf(mc_line_format, message);
}
