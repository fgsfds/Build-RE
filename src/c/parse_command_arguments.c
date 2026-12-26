/* With no vector, count the words without touching the command line. On
   the second pass remove quotes and escaped quotes in place. The three
   empty Watcom register contracts emit no instructions. */
char *arg_start(char *);
#pragma aux arg_start = parm [edi] value [edi] modify exact []
char current(char);
#pragma aux current = parm [al] value [al] modify exact []
unsigned int count_in_ecx(unsigned int count);
#pragma aux count_in_ecx = parm [ecx] value [ecx] modify exact []

unsigned int lot7p_parse_command_arguments(char *input, char **arguments, char **end)
{
    register unsigned int count;
    char * volatile resume;
    char * volatile start;
    char *output, *next;
    unsigned int new_count;

    count = count_in_ecx(0);

skip_space:
    while (*input == ' ' || *input == '\t')
        ++input;
    if (!*input)
        goto done;
    if (*input == '"') {
        ++input;
        start = input;
        output = input;
quoted_loop:
        if (*input == '"' || !*input)
            goto terminate_argument;
        if (*input == '\\' && (input[1] == '"' || input[1] == '\\'))
            ++input;
        next = input + 1;
        if (arguments)
            *output++ = current(*input);
        input = next;
        goto quoted_loop;
    }
    start = input;
    output = input;
unquoted_loop:
    if (!*input || *input == ' ' || *input == '\t')
        goto terminate_argument;
    if (*input == '\\' && input[1] == '"')
        ++input;
    next = input + 1;
    if (arguments)
        *output++ = current(*input);
    input = next;
    goto unquoted_loop;

terminate_argument:
    resume = input + 1;
    new_count = count + 1;
    if (arguments) {
        arguments[count] = arg_start(start);
        count = count_in_ecx(new_count);
        if (!*input) {
            *output = 0;
            goto done;
        }
        input = resume;
        *output = 0;
        goto skip_space;
    }
    count = count_in_ecx(new_count);
    if (!*input)
        goto done;
    input = resume;
    goto skip_space;

done:
    *end = input;
    return count;
}
