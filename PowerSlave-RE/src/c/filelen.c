/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
extern long lseek(int, long, int);
#pragma aux lseek modify exact [eax edx ebx];
extern int initial_origin_in_ebx(int);
#pragma aux initial_origin_in_ebx = parm [ebx] value [ebx] modify exact [];
extern long position_in_esi(long);
#pragma aux position_in_esi = parm [esi] value [esi] modify exact [];

long filelength(int descriptor);
#pragma aux filelength modify exact [eax];
long filelength(int descriptor)
{
    int handle = descriptor;
    int origin = initial_origin_in_ebx(1);
    long position = lseek(descriptor, 0, origin);
    long saved = position_in_esi(position);
    long length;
    if (position == -1)
        return position;
    length = lseek(handle, 0, 2);
    lseek(handle, saved, 0);
    return length;
}
