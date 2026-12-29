/* The trailing null entry also covers an option at the end. Return the
   next argument verbatim, even if it starts with a slash or dash. */
char flag(char);
#pragma aux flag = parm [ah] value [ah] modify exact []
extern int lot7p_argument_count;
extern char **lot7p_argument_vector;
int lot7p_compare_strings_ignore_case(const unsigned char *, const unsigned char *);

const char *lot7p_command_line_option_value(const char *name)
{
    register int i;
    const char *found = 0;
    for (i = 1; i < lot7p_argument_count; ++i) {
        const char *arg = lot7p_argument_vector[i];
        char first = flag(*arg);
        if ((first == '-' || first == '/') &&
            !lot7p_compare_strings_ignore_case((const unsigned char *)name, (const unsigned char *)(arg + 1))) {
            found = lot7p_argument_vector[++i];
            break;
        }
    }
    return found;
}
