extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy);
/* Keep the same register setup for the Watcom string-copy intrinsic. */
extern const char *source_in_esi(const char *);
#pragma aux source_in_esi = parm [esi] value [esi] modify exact [];
extern const char *saved_start(void);
#pragma aux saved_start = value [esi] modify exact [];
extern char *target_in_edi(char *);
#pragma aux target_in_edi = parm [edi] value [edi] modify exact [];
extern unsigned size_in_ebx(unsigned);
#pragma aux size_in_ebx = parm [ebx] value [ebx] modify exact [];
extern char *end_in_eax(char *);
#pragma aux end_in_eax = parm [eax] value [eax] modify exact [];

static char *pcopy(char **, char *, const char *, const char *);
#pragma aux pcopy modify exact [eax ebx ecx edx];
static char *pcopy(char **part, char *destination, const char *start, const char *end)
{
    unsigned length;
    char *target;

    source_in_esi(start);
    if (!part)
        return destination;
    length = size_in_ebx(end - saved_start());
    *part = destination;
    /* Reserve a byte for the terminator in the DOS path component. */
    if (length >= 147)
        length = size_in_ebx(146);
    target = target_in_edi(destination);
    memcpy(target, saved_start(), length);
    target = end_in_eax(destination + length);
    *target = 0;
    return end_in_eax(target + 1);
}

/* Split a DOS path into NUL-terminated components in the caller's buffer. */
extern void set_extension(const char *);
#pragma aux set_extension = parm [edi] modify exact [];
extern void set_scan(const char *);
#pragma aux set_scan = parm [esi] modify exact [esi];
extern const char *scan_position(void);
#pragma aux scan_position = value [esi] modify exact [];
extern char read_path_byte(char);
#pragma aux read_path_byte = parm [al] value [al] modify exact [];

extern void reset_extension(unsigned long zero);
#pragma aux reset_extension = parm [edi] modify exact [];

extern const char *extension_start(void);
#pragma aux extension_start = value [edi] modify exact [];
extern const char *path_begin(void);
#pragma aux path_begin = value [ebx] modify exact [];
extern char **directory_result(void);
#pragma aux directory_result = value [ecx] modify exact [];
extern char *continued_buffer(char *);
#pragma aux continued_buffer = parm [edx] value [edx] modify exact [];

extern void set_start(const char *);
#pragma aux set_start = parm [ebx] modify exact [];
extern void set_end(const char *);
#pragma aux set_end = parm [ecx] modify exact [];
extern const char *component_start(void);
#pragma aux component_start = value [ebx] modify exact [];
extern const char *component_end(void);
#pragma aux component_end = value [ecx] modify exact [];

extern char **result_in_eax(char **);
#pragma aux result_in_eax = parm [eax] value [eax] modify exact [];

char *_splitpath2(const char *, char *, char **, char **, char **, char **);
#pragma aux _splitpath2 modify exact [eax ebx ecx edx];
char *_splitpath2(const char *path, char *out, char **drive, char **directory,
                 char **basename, char **extension)
{
    char ch, *next;
    char **part;
    const char *name;

    set_scan(path);
    if (*path && scan_position()[1] == ':') {
        if (drive) {
            *drive = out;
            ch = read_path_byte(*scan_position());
            out[1] = ':';
            out[2] = '\0';
            out[0] = ch;
            out += 3;
        }
        set_scan(scan_position() + 2);
    } else if (drive) {
        *drive = out;
        *out = '\0';
        ++out;
    }

    /* A dot in a directory is ignored when a new component begins. */
    name = scan_position();
    set_start(scan_position());
reset_component:
    reset_extension(0);
    for (;;) {
        ch = read_path_byte(*scan_position());
        if (!ch)
            break;
        if (ch == '.') {
            set_extension(scan_position());
            set_scan(scan_position() + 1);
        } else {
            set_scan(scan_position() + 1);
            if (ch == '\\' || ch == '/') {
                name = scan_position();
                goto reset_component;
            }
        }
    }

    part = directory_result();
    next = continued_buffer(pcopy(part, out, path_begin(), name));
    if (!extension_start())
        set_extension(scan_position());
    part = result_in_eax(basename);
    set_start(name);
    set_end(extension_start());
    next = continued_buffer(pcopy(part, next, component_start(), component_end()));
    set_start(extension_start());
    set_end(scan_position());
    part = extension;
    next = pcopy(part, next, component_start(), component_end());
    return next;
}
