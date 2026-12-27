/* DOS process dispatch. Local routines keep their historical argument
   registers. SHELL_NAMES keeps the runtime's three adjacent strings. */
#define SHELL_NAMES "COMSPEC\0CMD\0COMMAND"

/* DOS function 3700h returns the configured switch character in DL. */
extern unsigned char dos_switch_character(void);
#pragma aux dos_switch_character = "push edx" "mov ah,37h" "mov al,0" "int 21h" "mov al,dl" "mov ah,0" "pop edx" value [al] modify exact [eax ecx];
extern void save_option(char *);
#pragma aux save_option = parm [ebx] modify exact [];
extern char *saved_option(void);
#pragma aux saved_option = value [ebx] modify exact [];
extern void release_command_register(void);
#pragma aux release_command_register = modify exact [eax];
extern char *command_result(char *);
#pragma aux command_result = parm [eax] value [eax] modify exact [];
extern unsigned char slash_in_dl(unsigned char);
#pragma aux slash_in_dl = parm [dl] value [dl] modify exact [];
extern char *current_option(void);
#pragma aux current_option = value [eax] modify exact [];
char *__Slash_C(char *, int);
#pragma aux __Slash_C modify exact [eax edx ecx];
char *__Slash_C(char *option, int force_slash)
{
    char *return_option;

    save_option(option);
    if (slash_in_dl((unsigned char)force_slash)) {
        *current_option() = '/';
        release_command_register();
    } else {
        unsigned char value = dos_switch_character();
        *saved_option() = value;
    }
    ((volatile char *)saved_option())[1] = 'c';
    release_command_register();
    return_option = command_result(saved_option());
    saved_option()[2] = 0;
    return return_option;
}

typedef struct DosFindResult {
    unsigned char bytes[44]; /* DOS DTA plus the original stack alignment byte. */
} DosFindResult;

/* Keep the original argument setup for the DOS find-first entry. */
extern unsigned find_with_attributes(const char *, DosFindResult *, unsigned);
#pragma aux find_with_attributes "_dos_findfirst_" parm [eax] [ebx] [edx] modify exact [eax ebx edx];

static int file_exists(const char *);
#pragma aux file_exists modify exact [eax];
static int file_exists(const char *path)
{
    DosFindResult result;
    return find_with_attributes(path, &result, 7) == 0;
}

extern void __ccmdline(const char *, const char *const *, char *, int);
#pragma aux __ccmdline parm [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx];
extern int dos_exec(int, const char *, char *, void *, const char *const *);
#pragma aux dos_exec "__dospawn" parm caller [] modify exact [eax];
/* Forward EDX to the tail builder before loading its argument vector. */
extern const char *incoming_path(void);
#pragma aux incoming_path = value [edx] modify exact [];
extern const char *path_in_esi(const char *);
#pragma aux path_in_esi = parm [esi] value [esi] modify exact [];
extern char *tail_in_edi(char *);
#pragma aux tail_in_edi = parm [edi] value [edi] modify exact [];

static int x_dospawn(int, const char *, char *, void *, const char *const *);
#pragma aux x_dospawn parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx];
static int x_dospawn(int mode, const char *path, char *tail, void *environment, const char *const *arguments)
{
    path = path_in_esi(path);
    tail = tail_in_edi(tail);
    __ccmdline(incoming_path(), arguments, tail, 0);
    return dos_exec(mode, path, tail, environment, arguments);
}

/* Prepare executable and batch launches for the DOS runtime. */
typedef void SpawnHook(void *);
#pragma aux SpawnHook parm [eax] modify exact [eax];
extern SpawnHook *__Save8087, *__Rest8087;
extern unsigned char _osmajor;

/* Local argument order lets Watcom stage the stack parameters while
   filling the original registers. The aliases name the actual callees. */
extern int child_environment(void **, const char *const *, const char *const *, void **,
                             unsigned *, unsigned *, int);
#pragma aux child_environment "__cenvarg_" parm [ebx] [edx] [eax] [ecx] modify exact [eax];
extern unsigned executable_name_length(const char *);
#pragma aux executable_name_length "strlen_" parm [eax] modify exact [eax];
extern void *spawn_malloc(unsigned);
#pragma aux spawn_malloc "_nmalloc_" parm [eax] modify exact [eax];
extern void release_near(void *);
#pragma aux release_near "_nfree_" parm [eax] modify exact [eax];
extern void spawn_free(void *);
#pragma aux spawn_free "free_" parm [eax] modify exact [eax];
extern unsigned stackavail(void);
#pragma aux stackavail modify exact [eax];
extern void _splitpath2(const char *, char *, const char **, const char **,
                       const char **, const char **);
#pragma aux _splitpath2 parm [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx];
extern void compose_path(const char *, const char *, const char *, char *, const char *);
#pragma aux compose_path "_makepath_" parm [ecx] [ebx] [edx] [eax] modify exact [eax ebx ecx edx];
extern int stricmp(const char *, const char *);
#pragma aux stricmp modify exact [eax];
extern void __set_errno(int);
#pragma aux __set_errno modify exact [eax];
extern void __set_doserrno(int);
#pragma aux __set_doserrno modify exact [eax];
extern int *__get_errno_ptr(void);
#pragma aux __get_errno_ptr modify exact [eax];
extern const char *getenv(const char *);
#pragma aux getenv modify exact [eax];
extern int spawnl(int, const char *, const char *, ...);
#pragma aux spawnl parm caller [] modify exact [eax];

/* Watcom addresses the path scratch and the saved x87 state through a single frame. */
#pragma pack(1)
typedef struct {
    unsigned char state[108];  /* 32-bit x87 save area */
    const char *base, *extension, *drive, *directory;
    char shell_switch[4];
    unsigned tail_size, environment_selector;
    void *environment_offset, *environment_heap, *tail_heap, *path_heap;
    char *extension_slot;
    const char *const *arguments;
    void *tail;
    int result;
    char *path;
    unsigned char shell_kind;
    unsigned char padding[3];
} SpawnFrame;
#pragma pack()

/* Bind C call arguments to the original Watcom registers. */
extern unsigned size_in_edx(unsigned);
#pragma aux size_in_edx = parm [edx] value [edx] modify exact [];
extern unsigned size_in_eax(unsigned);
#pragma aux size_in_eax = parm [eax] value [eax] modify exact [];
extern unsigned size_in_ebx(unsigned);
#pragma aux size_in_ebx = parm [ebx] value [ebx] modify exact [];
extern unsigned size_in_ecx(unsigned);
#pragma aux size_in_ecx = parm [ecx] value [ecx] modify exact [];
extern void *pointer_in_eax(const void *);
#pragma aux pointer_in_eax = parm [eax] value [eax] modify exact [];
extern void *pointer_in_edx(const void *);
#pragma aux pointer_in_edx = parm [edx] value [edx] modify exact [];
extern void *pointer_in_ebx(const void *);
#pragma aux pointer_in_ebx = parm [ebx] value [ebx] modify exact [];
extern void *pointer_in_ecx(const void *);
#pragma aux pointer_in_ecx = parm [ecx] value [ecx] modify exact [];
extern void *pointer_in_esi(const void *);
#pragma aux pointer_in_esi = parm [esi] value [esi] modify exact [];
extern void *pointer_in_edi(const void *);
#pragma aux pointer_in_edi = parm [edi] value [edi] modify exact [];
extern const char *original_path(void);
#pragma aux original_path = value [esi] modify exact [];

extern void *value_in_eax(void);
#pragma aux value_in_eax = value [eax] modify exact [];
extern void *value_in_ebx(void);
#pragma aux value_in_ebx = value [ebx] modify exact [];
extern void *value_in_ecx(void);
#pragma aux value_in_ecx = value [ecx] modify exact [];
extern unsigned size_from_edx(void);
#pragma aux size_from_edx = value [edx] modify exact [];
extern void *value_in_edx(void);
#pragma aux value_in_edx = value [edx] modify exact [];

/* As in Watcom's 386 malloc.h, each checked, aligned stack allocation
   stays live until the function's stack frame unwinds. */
extern void *stack_buffer(unsigned);
#pragma aux stack_buffer = "sub esp,eax" parm nomemory [eax] value [esp] modify exact nomemory [esp];
extern int int_in_eax(void);
#pragma aux int_in_eax = value [eax] modify exact [];
extern const char *extension_in_eax(void);
#pragma aux extension_in_eax = value [eax] modify exact [];

/* Each suffix includes its terminator. The assignment copies all five
   bytes to the current extension slot using ESI and ES:EDI. */
typedef struct { char text[5]; } SpawnExtension;
extern const SpawnExtension *extension_source(void);
#pragma aux extension_source = value [esi] modify exact [];
extern SpawnExtension __far *extension_destination(void);
#pragma aux extension_destination = value [es edi] modify exact [];
/* Copy DS to ES through a far pointer without changing its offset. */
extern void __far *data_segment(void);
#pragma aux data_segment = value [ds esi] modify exact [];
extern void path_segment(void __far *);
#pragma aux path_segment = parm [es esi] modify exact [es];

/* Only the dispatcher needs the Watcom stack probe. */
#pragma on(check_stack)
int spawnve(int, const char *, const char *const *, const char *const *);
#pragma aux spawnve modify exact [eax ebx ecx edx];
int spawnve(int mode, const char *path, const char *const *argv, const char *const *envp)
{
    int result;
    unsigned bytes, capacity;
    void *block;
    const char *extension, *batch;
    const char **base_slot, **suffix_slot;
    unsigned *selector;
    SpawnFrame frame;

    pointer_in_esi(path);
    frame.arguments = argv;
    pointer_in_edx(envp);
    frame.shell_kind = 0;
    if ((unsigned)int_in_eax() >= 2) {
        __set_errno(9);
return_failure:
        result = -1;
        goto done;
    }

    /* Watcom evaluates stacked arguments right to left. Stage the offset
       output in ECX before pushing the selector and loading the heap slot. */
    result = child_environment(&frame.environment_heap, value_in_edx(),
                               value_in_ebx(), value_in_ecx(),
                               (selector = pointer_in_eax(&frame.environment_selector),
                                pointer_in_ecx(&frame.environment_offset), selector),
                               &frame.tail_size, 0);
    frame.result = result;
    if (result == -1)
        goto done;

    bytes = size_in_eax(size_in_edx(executable_name_length(pointer_in_eax(original_path())) + 154));
    block = spawn_malloc(bytes);
    pointer_in_ebx(block);
    frame.path_heap = block;
    if (block)
        goto use_path_heap;
    bytes = size_in_ebx((size_in_ebx(size_from_edx() + 3)) & ~3U);
    capacity = stackavail();
    if (bytes >= capacity)
        goto fail_stack_path;
    pointer_in_eax(stack_buffer((unsigned)value_in_ebx()));
    goto check_stack_path;
fail_stack_path:
    size_in_eax(0);
check_stack_path:
    frame.path = value_in_eax();
    if (value_in_eax())
        goto split_executable_path;
    spawn_free(frame.environment_heap);
    goto return_failure;

use_path_heap:
    frame.path = pointer_in_eax(block);

split_executable_path:
    /* The final 147 bytes of the allocation hold the split components.
       EDX still carries the allocation size. Watcom stages the extension
       and base output pointers from right to left. */
    _splitpath2(original_path(), (char *)(size_from_edx() + (unsigned)frame.path),
               value_in_ebx(), value_in_ecx(),
               (base_slot = pointer_in_eax(&frame.base),
                size_in_edx(size_from_edx() - 147), base_slot),
               (suffix_slot = pointer_in_eax(&frame.extension),
                pointer_in_ebx(&frame.drive),
                pointer_in_ecx(&frame.directory), suffix_slot));
    __Save8087(pointer_in_eax(frame.state));
    block = spawn_malloc(frame.tail_size);
    pointer_in_edx(block);
    frame.tail_heap = block;
    if (block)
        goto use_tail_heap;
    bytes = size_in_edx(size_in_eax((size_in_eax(frame.tail_size + 3)) & ~3U));
    capacity = stackavail();
    if (bytes >= capacity)
        goto fail_stack_tail;
    pointer_in_eax(stack_buffer(size_in_eax(frame.tail_size + 3) & ~3U));
    goto check_stack_tail;
fail_stack_tail:
    size_in_eax(0);
check_stack_tail:
    frame.tail = value_in_eax();
    if (value_in_eax())
        goto check_relative_path;
    __set_errno(2);
    size_in_eax(10);
    frame.result = -1;
    __set_doserrno(int_in_eax());
    goto release_allocations;

use_tail_heap:
    frame.tail = pointer_in_eax(block);

check_relative_path:
    if (_osmajor >= 3 && !*frame.drive && !*frame.directory)
        frame.directory = ".\\";
    compose_path(frame.base, pointer_in_ebx(frame.directory),
                 pointer_in_edx(frame.drive), pointer_in_eax(frame.path),
                 frame.extension);
    __set_errno(1);

    extension = pointer_in_eax(frame.extension);
    if (!*extension)
        goto resolve_missing_extension;
    batch = pointer_in_edx(".bat");
    if (stricmp(extension_in_eax(), batch))
        goto explicit_executable;
    batch = pointer_in_eax(frame.path);
    frame.result = -1;
    if (file_exists(batch))
        goto run_batch;
    goto release_allocations;

explicit_executable:
    pointer_in_edx(frame.path);
    size_in_eax(int_in_eax() ^ int_in_eax());
    pointer_in_ebx(frame.tail);
    __set_errno(int_in_eax());
    result = x_dospawn(int_in_eax(), value_in_edx(), value_in_ebx(),
                       (size_in_eax(mode), frame.environment_heap), frame.arguments);
    goto save_result;

resolve_missing_extension:
    pointer_in_eax(frame.path);
    pointer_in_edx(frame.path);
    frame.extension_slot =
        pointer_in_edx((char *)value_in_edx() + executable_name_length(extension_in_eax()));
    if (frame.shell_kind) {
        __set_errno(1);
        goto check_com_result;
    }

    pointer_in_ebx(frame.tail);
    path_segment(data_segment());
    pointer_in_edi(value_in_edx());
    pointer_in_esi(".com");
    size_in_eax(int_in_eax() ^ int_in_eax());
    pointer_in_edx(frame.path);
    *extension_destination() = *extension_source();
    __set_errno(int_in_eax());
    result = x_dospawn(int_in_eax(), value_in_edx(), value_in_ebx(),
                       (size_in_eax(mode), frame.environment_heap), frame.arguments);
    frame.result = result;

check_com_result:
    if (*__get_errno_ptr() != 1)
        goto release_allocations;
    pointer_in_edi(frame.extension_slot);
    pointer_in_edx(frame.path);
    size_in_eax(int_in_eax() ^ int_in_eax());
    pointer_in_ebx(frame.tail);
    __set_errno(int_in_eax());
    path_segment(data_segment());
    pointer_in_esi(".exe");
    result = x_dospawn(int_in_eax(), value_in_edx(), value_in_ebx(),
                       (*extension_destination() = *extension_source(),
                        size_in_eax(mode), frame.environment_heap), frame.arguments);
    frame.result = result;
    if (*__get_errno_ptr() != 1)
        goto release_allocations;

    pointer_in_edi(frame.extension_slot);
    size_in_eax(int_in_eax() ^ int_in_eax());
    pointer_in_esi(".bat");
    __set_errno(int_in_eax());
    extension = pointer_in_eax(frame.path);
    *extension_destination() = *extension_source();
    if (!file_exists(extension))
        goto release_allocations;

run_batch:
    block = pointer_in_eax(frame.environment_heap);
    pointer_in_edx(frame.arguments);
    pointer_in_ebx(frame.tail);
    size_in_ecx(1);
    spawn_free(block);
    pointer_in_eax(frame.path);
    frame.environment_heap = 0;
    __ccmdline(value_in_eax(), (const char *const *)value_in_edx(), value_in_ebx(), (int)value_in_ecx());
    /* Stage the switch flag between the tail and path arguments. */
    result = spawnl(mode, getenv(SHELL_NAMES),
                    frame.shell_kind ? SHELL_NAMES + sizeof("COMSPEC")
                                     : SHELL_NAMES + sizeof("COMSPEC\0CMD"),
                    __Slash_C(frame.shell_switch, size_from_edx()),
                    (size_in_edx(frame.shell_kind), frame.path), frame.tail, (char *)0);

save_result:
    frame.result = result;

release_allocations:
    release_near(frame.tail_heap);
    release_near(frame.path_heap);
    spawn_free(frame.environment_heap);
    __Rest8087(pointer_in_eax(frame.state));
    result = frame.result;

done:
    return result;
}
