typedef unsigned uint32;

const char *saved_source(const char *);
#pragma aux saved_source = parm nomemory [esi] value [esi] modify exact [];

void __pascal mc_set_location(const char *, uint32, uint32);
#pragma aux (__pascal) mc_set_location modify exact [eax ebx ecx edx]
char *mc_append_text(char *, const char *);
#pragma aux mc_append_text modify exact [eax edx]

char *mc_checked_append(char *, const char *, const char *, uint32, uint32);
#pragma aux mc_checked_append parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]

char *mc_checked_append(char *destination, const char *source, const char *file, uint32 line,
                        uint32 capacity)
{
    mc_set_location(file, line, capacity);
    return mc_append_text(destination, saved_source(source));
}

const unsigned char mc_checked_append_padding[8] = {0};
