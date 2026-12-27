/* Retry a DOS process launch in each semicolon-separated PATH directory. */
extern unsigned length_in_ecx(unsigned);
#pragma aux length_in_ecx = parm [ecx] value [ecx] modify exact [];
extern int value_in_ecx(int);
#pragma aux value_in_ecx = parm [ecx] value [ecx] modify exact [];
extern int value_in_edx(int);
#pragma aux value_in_edx = parm [edx] value [edx] modify exact [];
extern const char *path_in_edi(const char *);
#pragma aux path_in_edi = parm [edi] value [edi] modify exact [];
/* Preserve the PATH search call and cursor registers. */
extern const char *path_in_eax(const char *);
#pragma aux path_in_eax = parm [eax] value [eax] modify exact [];
extern const char *path_in_ebx(const char *);
#pragma aux path_in_ebx = parm [ebx] value [ebx] modify exact [];
extern char *target_in_eax(char *);
#pragma aux target_in_eax = parm [eax] value [eax] modify exact [];

extern int spawnve(int, const char *, const char *const *, const char *const *);
#pragma aux spawnve modify exact [eax ebx ecx edx];
extern int *__get_errno_ptr(void);
#pragma aux __get_errno_ptr modify exact [eax];
extern char *getenv(const char *);
#pragma aux getenv parm [eax] modify exact [eax];
extern unsigned path_name_length(const char *);
#pragma aux path_name_length "strlen_" parm [eax] modify exact [eax];
extern const char *strchr(const char *, int);
#pragma aux strchr parm [eax] [edx] modify exact [eax edx];
extern void __set_errno(int);
#pragma aux __set_errno parm [eax] modify exact [eax];
extern void __set_doserrno(int);
#pragma aux __set_doserrno parm [eax] modify exact [eax];
extern void *copy_path_bytes(void *, const void *, unsigned);
#pragma aux copy_path_bytes "memcpy_" parm [eax] [edx] [ebx] modify exact [eax ebx edx];

extern int spawn_mode(void);
#pragma aux spawn_mode = value [eax] modify exact [];
extern const char *spawn_name(void);
#pragma aux spawn_name = value [edx] modify exact [];
extern const char *const *spawn_argv(void);
#pragma aux spawn_argv = value [ebx] modify exact [];
extern const char *const *spawn_envp(void);
#pragma aux spawn_envp = value [ecx] modify exact [];
extern void name_to_esi(const char *);
#pragma aux name_to_esi = parm [esi] modify exact [];
extern const char *original_name(void);
#pragma aux original_name = value [esi] modify exact [];
extern int last_status(void);
#pragma aux last_status = value [edx] modify exact [];
extern int first_status(void);
#pragma aux first_status = value [ecx] modify exact [];

extern const char *prefix_start(void);
#pragma aux prefix_start = value [ebx] modify exact [];
extern const char *prefix_end(void);
#pragma aux prefix_end = value [edi] modify exact [];
extern const char *copy_source(void);
#pragma aux copy_source = value [edx] modify exact [];
extern unsigned copy_length(void);
#pragma aux copy_length = value [ebx] modify exact [];
extern char *current_target(void);
#pragma aux current_target = value [eax] modify exact [];
enum { SEARCH_PATH_BYTES = 144 };
#pragma pack(push, 1)
typedef struct {
    char path[SEARCH_PATH_BYTES];
    volatile unsigned maximum_prefix;
    const char *const *saved_envp;
    const char *const *saved_argv;
    unsigned name_length;
} SearchLocals;
#pragma pack(pop)
extern unsigned size_in_eax(unsigned);
#pragma aux size_in_eax = parm [eax] value [eax] modify exact [];
extern const char *path_to_edx(const char *);
#pragma aux path_to_edx = parm [edx] value [edx] modify exact [];
extern unsigned length_to_ebx(unsigned);
#pragma aux length_to_ebx = parm [ebx] value [ebx] modify exact [];
extern const char *const *env_to_ecx(const char *const *);
#pragma aux env_to_ecx = parm [ecx] value [ecx] modify exact [];
extern const char *const *argv_to_ebx(const char *const *);
#pragma aux argv_to_ebx = parm [ebx] value [ebx] modify exact [];
extern int mode_to_eax(int);
#pragma aux mode_to_eax = parm [eax] value [eax] modify exact [];

int spawnvpe(int, const char *, const char *const *, const char *const *);
#pragma aux spawnvpe modify exact [eax ebx ecx edx];
int spawnvpe(int mode, const char *name, const char *const *argv, const char *const *envp)
{
    unsigned length;
    const char *end;
    char *target;
    int result, delimiter;
    SearchLocals state;

    name_to_esi(name);
    state.saved_argv = argv;
    state.saved_envp = envp;
    result = spawnve(mode, name, argv, envp);
    value_in_ecx(result);
    value_in_edx(result);
    if (result != -1 || *__get_errno_ptr() != 1 ||
        original_name()[0] == '\\' || !original_name()[0] || original_name()[1] == ':')
        goto return_result;
    if (!path_in_eax(path_in_ebx(getenv("PATH")))) {
        result = first_status();
        goto done;
    }

    state.name_length = size_in_eax(path_name_length(path_in_eax(original_name())) + 1);
    state.maximum_prefix = size_in_eax(size_in_eax(SEARCH_PATH_BYTES) - state.name_length);
check_component:
    if (!*prefix_start())
        goto return_result;
    delimiter = value_in_edx(';');
    end = path_in_eax(path_in_edi(strchr(path_in_eax(prefix_start()), delimiter)));
    if (!end)
        path_in_edi(prefix_start() + path_name_length(path_in_eax(prefix_start())));

    length = length_in_ecx((unsigned)(prefix_end() - prefix_start()));
    if (length > state.maximum_prefix) {
        __set_errno(2);
        __set_doserrno(10);
        result = -1;
        goto done;
    }
    target = target_in_eax(state.path);
    path_to_edx(prefix_start());
    length_to_ebx(length);
    copy_path_bytes(target, copy_source(), copy_length());
    target = target_in_eax(state.path + length);
    if (target[-1] != '\\') {
        *current_target() = '\\';
        target_in_eax(current_target() + 1);
    }
    length_to_ebx(state.name_length);
    path_to_edx(original_name());
    env_to_ecx(state.saved_envp);
    copy_path_bytes(current_target(), copy_source(), copy_length());
    mode_to_eax(mode);
    path_to_edx(state.path);
    argv_to_ebx(state.saved_argv);
    result = spawnve(spawn_mode(), spawn_name(), spawn_argv(), spawn_envp());
    value_in_edx(result);
    if (result == -1 && *__get_errno_ptr() == 1 && *prefix_end() == ';') {
        path_in_ebx(prefix_end() + 1);
        goto check_component;
    }

return_result:
    result = last_status();
done:
    return result;
}
