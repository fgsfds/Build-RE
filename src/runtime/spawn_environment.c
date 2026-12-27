/* Build the child environment and command line in one DOS runtime member. */
extern char copy_byte_in_bl(char);
#pragma aux copy_byte_in_bl = parm [bl] value [bl] modify exact [];
static char *stpcpy(char *, const char *);
#pragma aux stpcpy modify exact [eax edx];
static char *stpcpy(char *dest, const char *source)
{
    char ch;
    for (;;) {
        ch = copy_byte_in_bl(*source);
        *dest = ch;
        if (!ch)
            return dest;
        ++dest;
        ++source;
    }
}

/* Build the DOS environment block and measure the child command tail. */
/* Bind C sizing and cursor updates to the DOS runtime registers. */
extern void size_to_ebx(unsigned);
#pragma aux size_to_ebx = parm [ebx] modify exact [];
extern void entry_to_edx(const char **);
#pragma aux entry_to_edx = parm [edx] modify exact [];
extern unsigned environment_size(void);
#pragma aux environment_size = value [ebx] modify exact [];
extern void copy_to_ecx(const char **);
#pragma aux copy_to_ecx = parm [ecx] modify exact [];
extern void env_to_eax(char *);
#pragma aux env_to_eax = parm [eax] modify exact [];
extern void tail_to_edx(unsigned);
#pragma aux tail_to_edx = parm [edx] modify exact [];
extern void argv_to_esi(const char **);
#pragma aux argv_to_esi = parm [esi] modify exact [];
extern const char *entry_to_eax(const char *);
#pragma aux entry_to_eax = parm [eax] value [eax] modify exact [];
extern unsigned size_in_eax(unsigned);
#pragma aux size_in_eax = parm [eax] value [eax] modify exact [];
extern void size_to_eax(unsigned);
#pragma aux size_to_eax = parm [eax] modify exact [];
extern unsigned argument_length(void);
#pragma aux argument_length = value [eax] modify exact [];

extern void *allocation_in_eax(void *);
#pragma aux allocation_in_eax = parm [eax] value [eax] modify exact [];
extern void *current_allocation(void);
#pragma aux current_allocation = value [eax] modify exact [];

extern const char **environ;
extern unsigned _amblksiz;

extern unsigned entry_length(const char *);
#pragma aux entry_length "strlen_" parm [eax] modify exact [eax];
extern void *near_environment(unsigned);
#pragma aux near_environment "_nmalloc_" parm [eax] modify exact [eax];
extern void *allocate_environment(unsigned);
#pragma aux allocate_environment "malloc_" parm [eax] modify exact [eax];
extern void release_environment(void *);
#pragma aux release_environment "free_" parm [eax] modify exact [eax];
extern void __set_errno(int);
#pragma aux __set_errno parm [eax] modify exact [eax];
extern void __set_doserrno(int);
#pragma aux __set_doserrno parm [eax] modify exact [eax];
extern char *strcpy(char *, const char *);
#pragma aux strcpy parm [eax] [edx] modify exact [eax edx];

extern const char **provided_environment(void);
#pragma aux provided_environment = value [edx] modify exact [];
extern void use_environment(const char **);
#pragma aux use_environment = parm [edi] modify exact [];
extern const char **environment_entries(void);
#pragma aux environment_entries = value [edi] modify exact [];
extern const char **entry_cursor(void);
#pragma aux entry_cursor = value [edx] modify exact [];
extern const char **program_arguments(void);
#pragma aux program_arguments = value [esi] modify exact [];

extern unsigned first_allocation_size(void);
#pragma aux first_allocation_size = value [eax] modify exact [];
extern const char **copy_cursor(void);
#pragma aux copy_cursor = value [ecx] modify exact [];
extern char *environment_end(void);
#pragma aux environment_end = value [eax] modify exact [];

extern unsigned tail_length(void);
#pragma aux tail_length = value [edx] modify exact [];
extern const char *argument_in_eax(void);
#pragma aux argument_in_eax = value [eax] modify exact [];

typedef struct {
    unsigned heap_unit;
    void **heap_slot;
} EnvironmentLocals;
int __cenvarg(const char **, const char **, void **, void **, unsigned *, unsigned *, int);
#pragma aux __cenvarg modify exact [eax ebx ecx edx];
int __cenvarg(const char **argv, const char **env, void **heap_block,
                            void **offset, unsigned *selector, unsigned *tail_allocation, int include_name)
{
    void *allocated;
    const char *entry;
    unsigned size;
    unsigned alignment;
    int result;
    volatile EnvironmentLocals saved;

    argv_to_esi(argv);
    use_environment(provided_environment());
    saved.heap_slot = heap_block;
    if (!provided_environment())
        use_environment(environ);
    size_to_ebx(0);
    if (environment_entries()) {
        entry_to_edx(environment_entries());
        goto check_environment;
        do {
            size_to_eax(entry_length(*entry_cursor()) + 1);
            entry_to_edx(entry_cursor() + 1);
            size_to_ebx(environment_size() + argument_length());
check_environment:;
        } while (*entry_cursor());
    }
    size_to_ebx(environment_size() + 1);
    if (include_name) {
        size_to_eax(entry_length(*program_arguments()) + 3);
        size_to_ebx(environment_size() + argument_length());
    }

    alignment = _amblksiz;
    size_to_ebx(environment_size() + 15);
    saved.heap_unit = size_in_eax(alignment);
    size_to_eax(environment_size());
    _amblksiz = 16;
    allocated = allocation_in_eax(near_environment(first_allocation_size()));
    if (!allocated) {
        allocated = allocation_in_eax(allocate_environment(environment_size()));
        if (!allocated) {
            __set_errno(5);
            __set_doserrno(8);
            _amblksiz = size_in_eax(saved.heap_unit);
failure:
            result = -1;
            goto done;
        }
    }

    _amblksiz = saved.heap_unit;
    *saved.heap_slot = current_allocation();
    *selector = 0;
    *offset = current_allocation();
    if (environment_entries()) {
        copy_to_ecx(environment_entries());
        goto check_copy;
        do {
            env_to_eax(stpcpy(environment_end(), *copy_cursor()) + 1);
            copy_to_ecx(copy_cursor() + 1);
check_copy:;
        } while (*copy_cursor());
    }
    *environment_end() = 0;
    env_to_eax(environment_end() + 1);
    if (include_name) {
        env_to_eax(environment_end() + 1);
        env_to_eax(environment_end() + 1);
        strcpy(environment_end(), *program_arguments());
    }

    tail_to_edx(0);
    if (*program_arguments()) {
        argv_to_esi(program_arguments() + 1);
        goto check_argument;
        do {
            if (tail_length())
                tail_to_edx(tail_length() + 1);
            size = entry_length(argument_in_eax());
            argv_to_esi(program_arguments() + 1);
            tail_to_edx(tail_length() + size_in_eax(size));
check_argument:
            entry = entry_to_eax(*program_arguments());
        } while (entry);
    }
    if (tail_length() > 126) {
        __set_errno(2);
        __set_doserrno(10);
        release_environment(*saved.heap_slot);
        goto failure;
    }
    *tail_allocation = 144;
    result = size_in_eax(environment_size() >> 4);

done:
    return result;
}

/* Preserve the argument cursor and output registers across the string copy. */
extern const char *const *arguments_in_esi(const char *const *);
#pragma aux arguments_in_esi = parm [esi] value [esi] modify exact [];
extern char *current_tail(void);
#pragma aux current_tail = value [ebx] modify exact [];
extern char *tail_in_ebx(char *);
#pragma aux tail_in_ebx = parm [ebx] value [ebx] modify exact [];
extern char *tail_in_edx(char *);
#pragma aux tail_in_edx = parm [edx] value [edx] modify exact [];
extern unsigned char tail_low_byte(void);
#pragma aux tail_low_byte = value [bl] modify exact [];
extern unsigned char length_in_dl(unsigned char);
#pragma aux length_in_dl = parm [dl] value [dl] modify exact [];

void __ccmdline(const char *, const char *const *, char *, int);
#pragma aux __ccmdline modify exact [eax ebx edx];
void __ccmdline(const char *file, const char *const *arguments, char *tail, int plain)
{
    char *volatile original_tail;
    arguments = arguments_in_esi(arguments);
    original_tail = tail;
    if (!plain)
        tail_in_ebx(current_tail() + 1);
    /* Skip argv[0] and join the remaining arguments with spaces. */
    if (*arguments) {
        ++arguments;
        if (*arguments) {
            do {
                char *end = stpcpy(current_tail(), *arguments);
                ++arguments;
                tail_in_edx(end);
                tail_in_ebx(end);
                if (!*arguments)
                    break;
                tail_in_ebx(end + 1);
                *end = ' ';
            } while (1);
        }
    }
    if (plain) {
        *current_tail() = 0;
        return;
    }
    {
        /* DOS command tails have a length byte and end with a carriage return. */
        unsigned char length = length_in_dl(tail_low_byte());
        *current_tail() = '\r';
        length = length_in_dl(length - (unsigned long)original_tail);
        tail_in_ebx(original_tail);
        length = length_in_dl(length - 1);
        *current_tail() = length;
    }
}
