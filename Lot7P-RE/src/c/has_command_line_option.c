/* Include the first user argument. The two empty register constraints
   leave the index in EBX and the prefix in AH. */
void index_in_ebx(int);
#pragma aux index_in_ebx = parm [ebx] modify exact []
char flag(char);
#pragma aux flag = parm [ah] value [ah] modify exact []
extern int lot7p_argument_count;
extern char **lot7p_argument_vector;
int lot7p_compare_strings_ignore_case(const unsigned char *, const unsigned char *);

int lot7p_has_command_line_option(const char *name)
{
    int i;
    int found = 0;
    for (i = 1; i < lot7p_argument_count; ++i) {
        const char *arg = lot7p_argument_vector[i];
        char first = flag(*arg);
        if ((first == '-' || first == '/') &&
            !lot7p_compare_strings_ignore_case((const unsigned char *)name, (const unsigned char *)(arg + 1))) {
            index_in_ebx(i);
            found = 1;
            break;
        }
    }
    return found;
}
