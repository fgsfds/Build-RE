/* Build a DOS path, normalizing slash style to the first one encountered. */
extern char separator_byte(void);
#pragma aux separator_byte = value [al] modify exact [];
extern char low_byte(unsigned);
#pragma aux low_byte = parm [eax] value [al] modify exact [];
static char pickup(unsigned, volatile char *);
#pragma aux pickup modify exact [eax];
static char pickup(unsigned value, volatile char *saved)
{
    char separator = low_byte(value);
    if (separator == '\\' || separator == '/') {
        if (!*saved)
            *saved = separator_byte();
        return *saved;
    }
    return separator;
}

extern void set_start(const char *);
#pragma aux set_start = parm [ebx] modify exact [];
extern char *path_begin(void);
#pragma aux path_begin = value [ebx] modify exact [];
extern void clear_input(unsigned);
#pragma aux clear_input = parm [eax] modify exact [];
extern void set_slash(volatile char *);
#pragma aux set_slash = parm [edx] modify exact [];
extern void set_directory(const char *);
#pragma aux set_directory = parm [ebx] modify exact [];
extern void set_basename(const char *);
#pragma aux set_basename = parm [ecx] modify exact [];
extern void set_al(char);
#pragma aux set_al = parm [al] modify exact [];
extern char in_bh(char);
#pragma aux in_bh = parm [bh] value [bh] modify exact [];
extern char in_dl(char);
#pragma aux in_dl = parm [dl] value [dl] modify exact [];
extern char in_dh(char);
#pragma aux in_dh = parm [dh] value [dh] modify exact [];
extern char high_separator_byte(char);
#pragma aux high_separator_byte = parm [ah] value [ah] modify exact [eax];
extern char *path_output(void);
#pragma aux path_output = value [esi] modify exact [];
extern void set_path_output(char *);
#pragma aux set_path_output = parm [esi] modify exact [esi];
extern const char *drive_input(void);
#pragma aux drive_input = value [edx] modify exact [];
extern char byte_in_al(char);
#pragma aux byte_in_al = parm [al] value [al] modify exact [];
extern const char *directory_input(void);
#pragma aux directory_input = value [ebx] modify exact [];
extern unsigned current_separator_input(void);
#pragma aux current_separator_input = value [eax] modify exact [];
extern char *separator_buffer(void);
#pragma aux separator_buffer = value [edx] modify exact [];
extern const char *basename_input(void);
#pragma aux basename_input = value [ecx] modify exact [];

extern const char *extension_input(void);
#pragma aux extension_input = value [edi] modify exact [];
extern void set_extension_input(const char *);
#pragma aux set_extension_input = parm [edi] modify exact [];

void _makepath(char *, const char *, const char *, const char *, const char *);
#pragma aux _makepath modify exact [eax ebx ecx edx];
void _makepath(char *out, const char *drive, const char *directory, const char *base,
               const char *extension)
{
    /* The original keeps the selected slash style in a one-byte stack slot. */
    volatile char saved_slash;
    char separator, current;

    set_extension_input(extension);
    set_path_output(out);
    saved_slash = high_separator_byte(0);
    if (drive_input()) {
        current = byte_in_al(*drive_input());
        if (current) {
            *path_output() = current;
            set_path_output(path_output() + 1);
            *path_output() = ':';
            set_path_output(path_output() + 1);
        }
    }

    *path_output() = '\0';
    if (directory_input() && *directory_input()) {
        do {
            clear_input(0);
            set_slash(&saved_slash);
            set_al(*directory_input());
            set_directory(directory_input() + 1);
            *path_output() = pickup(current_separator_input(), separator_buffer());
            current = in_dl(*directory_input());
            set_path_output(path_output() + 1);
        } while (current);
        if (!saved_slash)
            saved_slash = '\\';
        separator = in_bh(saved_slash);
        if (separator == path_output()[-1])
            set_path_output(path_output() - 1);
        else
            *path_output() = separator;
    }
    if (!saved_slash)
        saved_slash = '\\';

    set_start(path_output() + 1);
    if (basename_input()) {
        clear_input(0);
        set_slash(&saved_slash);
        set_al(*basename_input());
        current = pickup(current_separator_input(), separator_buffer());
        separator = in_dh(saved_slash);
        if (current != separator && separator == *path_output())
            set_path_output(path_begin());
        for (;;) {
            current = in_dl(*basename_input());
            if (!current)
                break;
            clear_input(0);
            set_al(current);
            set_slash(&saved_slash);
            set_basename(basename_input() + 1);
            current = pickup(current_separator_input(), separator_buffer());
            *path_output() = current;
            set_path_output(path_output() + 1);
        }
    } else if (in_dl(saved_slash) == *path_output()) {
        set_path_output(path_begin());
    }

    if (extension_input()) {
        current = in_dh(*extension_input());
        if (current) {
            if (current == '.')
                goto copy_extension;
            *path_output() = '.';
advance_extension_output:
            set_path_output(path_output() + 1);
copy_extension:
            current = in_bh(*extension_input());
            if (current) {
                set_extension_input(extension_input() + 1);
                *path_output() = current;
                goto advance_extension_output;
            }
        }
    }
    *path_output() = '\0';
}
