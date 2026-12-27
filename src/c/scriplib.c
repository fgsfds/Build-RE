/* Adapted for PowerSlave from the MACT token and script routines in
 * Deer-RE. See docs/C-RESTORATION-PROGRESS.md for source history. */
//-------------------------------------------------------------------------
/*
Copyright (C) 1996, 2003 - 3D Realms Entertainment

This file is NOT part of Duke Nukem 3D version 1.5 - Atomic Edition
However, it is either an older version of a file that is, or is
some test code written during the development of Duke Nukem 3D.
This file is provided purely for educational interest.

Duke Nukem 3D is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms
*/

#include <string.h>
#include <stdarg.h>
#include "scriplib.h"
#pragma intrinsic(strlen, strcpy, strcat, memcpy)

extern void SafeClose(int handle);
extern void SafeWrite(int handle, void *buffer, long count);
extern int atoi(const char *s);
extern double strtod(const char *s, char **endptr);
extern int vsprintf(char *buf, const char *fmt, va_list ap);

extern void Error(const char *fmt, ...);
extern int SafeOpenWrite(const char *filename, int filetype);
extern void SafeFree(void *ptr);
extern int sscanf(const char *str, const char *fmt, ...);

extern long LoadFile(const char *, void **);
extern void *_nmalloc(unsigned int size);
extern void *SafeMalloc(long size);
extern char *_ltoa(long value, char *buf, int radix);

static int ScriptGrabbed = 0;
static ScriptSection_t *currentsection = 0;
static int scriptsaveactive = 0;

#pragma data_seg("_BSS", "BSS")
static char scriptfilename[128] = {0};
char token[128] = {0};
static char *script_p = 0;
static int scriptline = 0;
static int scripthandle = 0;
static ScriptSection_t *script = 0;
static char *scriptend_p = 0;
static void *scriptbuffer = 0;
static int tokenready = 0;
#pragma data_seg()

void ResetScript(void) {
    script_p = scriptbuffer;
    scriptline = 1;
    tokenready = 0;
}

void FreeScriptSection(ScriptSection_t *section) {
    ScriptEntry_t *entry, *next;
    entry = section->entries->nextentry;
    while (entry != section->entries) {
        next = entry;
        entry = entry->nextentry;
        next->preventry->nextentry = next->nextentry;
        next->nextentry->preventry = next->preventry;
        next->nextentry = next;
        next->preventry = next;
        SafeFree(next);
    }
    SafeFree(section->entries);
    section->entries = 0;
}

/* Each name and value points into the original text. Only the list nodes
   and the script buffer itself own allocations. */
void FreeScript(void) {
    ScriptSection_t *section, *next;
    if (!ScriptGrabbed)
        return;
    section = script->nextsection;
    while (section != script) {
        next = section;
        section = section->nextsection;
        FreeScriptSection(next);
        next->prevsection->nextsection = next->nextsection;
        next->nextsection->prevsection = next->prevsection;
        next->nextsection = next;
        next->prevsection = next;
        SafeFree(next);
    }
    SafeFree(script);
    SafeFree(scriptbuffer);
    ScriptGrabbed = 0;
}

void InitScript(void) {
    if (ScriptGrabbed == 1) {
        FreeScript();
    }
    script = (ScriptSection_t *)_nmalloc(16);
    currentsection = 0;
    script->prevsection = script;
    ScriptGrabbed = 1;
    script->nextsection = script;
}

ScriptSection_t *SectionExists(char *sectionname) {
    ScriptSection_t *node;
    for (node = script->nextsection; node != script; node = node->nextsection) {
        if (stricmp(sectionname, node->name) == 0) {
            return node;
        }
    }
    return 0;
}

void AddScriptSection(char *sectionname) {
    if (!SectionExists(sectionname)) {
        ScriptSection_t *section = (ScriptSection_t *)SafeMalloc(sizeof(ScriptSection_t));
        section->nextsection = script;
        section->prevsection = script->prevsection;
        script->prevsection->nextsection = section;
        script->prevsection = section;
        section->name = sectionname;
        section->entries = (ScriptEntry_t *)_nmalloc(sizeof(ScriptEntry_t));
        section->entries->preventry = section->entries;
        section->entries->nextentry = section->entries;
    }
    currentsection = SectionExists(sectionname);
}

ScriptEntry_t *EntryExists(ScriptSection_t *section, char *entryname) {
    ScriptEntry_t *node;
    for (node = section->entries->nextentry; node != section->entries; node = node->nextentry) {
        if (stricmp(entryname, node->name) == 0) {
            return node;
        }
    }
    return 0;
}

void AddScriptEntry(char *entryname, char *entryvalue) {
    ScriptEntry_t *entry;
    if (!currentsection) {
        Error("No current section adding %s", entryname);
    }
    if (!EntryExists(currentsection, entryname)) {
        entry = (ScriptEntry_t *)SafeMalloc(sizeof(ScriptEntry_t));
        entry->nextentry = currentsection->entries;
        entry->preventry = currentsection->entries->preventry;
        currentsection->entries->preventry->nextentry = entry;
        currentsection->entries->preventry = entry;
    } else {
        entry = EntryExists(currentsection, entryname);
    }
    entry->name = entryname;
    entry->value = entryvalue;
}

/* The DOS token reader expects lines terminated by CR/LF. */
int SkipToEOL(char **p) {
    while ((int)**p != '\n') {
        if (*p >= scriptend_p)
            return 1;
        ++*p;
    }
    return 0;
}

void CheckParseOverflow(void) {
    if (script_p >= scriptend_p) {
        Error("End of script reached prematurely\n");
    }
}

void SkipWhiteSpace(int crossline) {
    for (;;) {
        CheckParseOverflow();
        while ((int)*script_p <= ' ') {
            if ((int)*script_p++ == '\n') {
                if (!crossline)
                    Error("Line %i is incomplete\nin file %s\n", scriptline, scriptfilename);
                ++scriptline;
            }
            CheckParseOverflow();
        }
        if ((int)*script_p != ';')
            break;
        SkipToEOL(&script_p);
    }
}

void UnGetToken(void) {
    tokenready = 1;
}

void GetToken(int crossline, int whole_line) {
    char *start;
    int length;
    if (tokenready) {
        tokenready = 0;
        return;
    }
    SkipWhiteSpace(crossline);
    if (whole_line) {
        start = script_p;
        if (!SkipToEOL(&script_p)) {
            /* The LF stays at the cursor. Drop the preceding CR. */
            length = script_p - start - 1;
            if (length < 128) {
                memcpy(token, start, length);
                token[length] = 0;
            } else
                Error("Token too large on line %i\nin file %s\n", scriptline, scriptfilename);
        }
    } else {
        start = token;
        while ((int)*script_p > ' ' && (int)*script_p != ';') {
            *start++ = *script_p++;
            if (script_p == scriptend_p)
                break;
            if (start == &token[128])
                Error("Token too large on line %i\nin file %s\n", scriptline, scriptfilename);
        }
        *start = 0;
    }
}

void DecodeToken(void) {
    char *start, *separator;
    if ((int)*script_p == '[') {
        start = ++script_p;
        while ((int)*script_p != ']') {
            if ((int)*script_p == '\n')
                Error("No matching bracket found for section %s\n", start);
            ++script_p;
            CheckParseOverflow();
        }
        *script_p = 0;
        AddScriptSection(start);
        SkipToEOL(&script_p);
        return;
    }
    start = script_p;
    for (;;) {
        int ch = *script_p;
        if (ch <= ' ' || ch == '=')
            break;
        ++script_p;
        CheckParseOverflow();
    }
    separator = script_p;
    if ((int)*separator != '=') {
        *separator = 0;
        SkipWhiteSpace(1);
        if ((int)*script_p != '=')
            Error("No entry separator found for %s\n", start);
        separator = script_p;
    }
    *separator = 0;
    SkipWhiteSpace(1);
    AddScriptEntry(start, script_p);
    SkipToEOL(&script_p);
}

int TokenAvailable(int crossline) {
    char *p = script_p;
    if (p >= scriptend_p)
        return 0;
    for (;;) {
        while ((int)*p <= ' ') {
            if ((int)*p == '\n' && !crossline)
                Error("Line %i is incomplete\nin file %s\n", scriptline, scriptfilename);
            if (++p >= scriptend_p)
                return 0;
        }
        if ((int)*p == ';') {
            if (SkipToEOL(&p) == 1)
                return 0;
        } else
            break;
    }
    return 1;
}

int NumberOfScriptSections(void) {
    ScriptSection_t *node;
    int count = 0;
    for (node = script->nextsection; node != script; node = node->nextsection) {
        count++;
    }
    return count;
}

char *ScriptSection(int which) {
    ScriptSection_t *node;
    int i = 0;
    for (node = script->nextsection; node != script; node = node->nextsection) {
        if (i == which) {
            break;
        }
        i++;
    }
    if (node == script) {
        Error("There are only %ld section, section %ld could not be found\n",
              (long)NumberOfScriptSections(), (long)which);
    }
    return node->name;
}

int NumberOfScriptEntries(char *sectionname) {
    ScriptSection_t *section;
    ScriptEntry_t *node;
    int count = 0;
    section = SectionExists(sectionname);
    if (section) {
        for (node = section->entries->nextentry; node != section->entries; node = node->nextentry) {
            count++;
        }
    }
    return count;
}

char *ScriptEntry(char *sectionname, int which) {
    ScriptSection_t *section;
    ScriptEntry_t *node;
    int i = 0;
    section = SectionExists(sectionname);
    for (node = section->entries->nextentry; node != section->entries; node = node->nextentry) {
        if (i == which) {
            break;
        }
        i++;
    }
    if (node == section->entries) {
        Error("There are only %ld entries in section %s, entry %ld could not be found\n",
              (long)NumberOfScriptEntries(sectionname), sectionname, (long)which);
    }
    return node->name;
}

void LoadScript(char *filename, int tokens_only) {
    long length;
    int done;
    InitScript();
    length = LoadFile(filename, &scriptbuffer);
    strcpy(scriptfilename, filename);
    ResetScript();
    scriptend_p = script_p + length;
    done = 0;
    if (!tokens_only) {
        while (!done) {
            if (!TokenAvailable(1))
                done = 1;
            else {
                SkipWhiteSpace(1);
                DecodeToken();
            }
        }
    }
}

char *ReadScriptRaw(char *sectionname, char *entryname) {
    ScriptSection_t *section;
    ScriptEntry_t *entry;
    char *value;
    if (!ScriptGrabbed)
        Error("ReadScriptRaw called with no script grabbed\n");
    value = 0;
    section = SectionExists(sectionname);
    if (section) {
        entry = EntryExists(section, entryname);
        if (entry)
            value = entry->value;
    }
    return value;
}

/* Reading a quoted value replaces the closing quote in the script buffer. */
void ReadScriptString(char *sectionname, char *entryname, char *dest) {
    char *raw, *value;
    value = ReadScriptRaw(sectionname, entryname);
    if (value) {
        raw = value;
        if ((int)*raw != '"')
            Error("ReadScriptString: no %c found\n", '"');
        ++raw;
        while ((int)*raw != '"') {
            ++raw;
            if (raw - value > 80)
                Error("ReadScriptString: no %c found at end of string %s", '"', value);
        }
        *raw = 0;
        strcpy(dest, value + 1);
    }
}

void ReadScriptDoubleString(char *sectionname, char *entryname, char *dest1, char *dest2) {
    char *raw, *value;
    value = ReadScriptRaw(sectionname, entryname);
    if (value) {
        raw = value;
        if ((int)*raw != '"')
            Error("ReadScriptString: no %c found\n", '"');
        ++raw;
        while ((int)*raw != '"') {
            ++raw;
            if (raw - value > 80)
                Error("ReadScriptDoubleString: no %c found at end of string %s", '"', value);
        }
        *raw = 0;
        strcpy(dest1, ++value);
        while ((int)*raw != '"') {
            ++raw;
            if (raw - value > 80)
                Error("ReadScriptDoubleString: no %c found at start of string2 %s", '"', value);
        }
        value = ++raw;
        while ((int)*raw != '"') {
            ++raw;
            if (raw - value > 80)
                Error("ReadScriptDoubleString: no %c found at end of string2 %s", '"', value);
        }
        *raw = 0;
        strcpy(dest2, value);
    }
}

int ReadScriptNumber(char *sectionname, char *entryname, ScriptNumber *number) {
    char *raw = ReadScriptRaw(sectionname, entryname);
    if (raw) {
        if ((int)*raw == '~')
            return 1;
        if ((int)raw[0] == '0' && (int)raw[1] == 'x')
            sscanf(raw + 2, "%x", &number->hexadecimal);
        else
            sscanf(raw, "%ld", &number->decimal);
    }
    return 0;
}

void OpenSaveScript(char *filename) {
    if (scriptsaveactive) {
        Error("OpenSaveScript called while another script is still open\n");
    }
    scriptsaveactive = 1;
    scripthandle = SafeOpenWrite(filename, 1);
}

void CloseSaveScript(void) {
    if (scriptsaveactive) {
        scriptsaveactive = 0;
        SafeClose(scripthandle);
    }
}

void SafeWriteString(int handle, const char *str) {
    SafeWrite(handle, (void *)str, strlen(str));
}

void WriteScriptComment(const char *comment) {
    char ch[10];
    ch[1] = 0;
    ch[0] = ';';
    SafeWriteString(scripthandle, ch);
    SafeWriteString(scripthandle, comment);
    ch[0] = '\n';
    SafeWriteString(scripthandle, ch);
}

/* The formatted comment must contain 1 to 199 bytes. */
void WriteScriptMultiComment(const char *fmt, ...) {
    char text[200];
    char ch[10];
    va_list ap;
    va_start(ap, fmt);
    vsprintf(text, fmt, ap);
    va_end(ap);
    ch[1] = 0;
    ch[0] = ';';
    SafeWriteString(scripthandle, ch);
    SafeWriteString(scripthandle, text);
    if ((int)text[strlen(text) - 1] != '\n') {
        ch[0] = '\n';
        SafeWriteString(scripthandle, ch);
    }
}

void WriteScriptEOL(void) {
    char ch[10];
    ch[1] = 0;
    ch[0] = '\n';
    SafeWriteString(scripthandle, ch);
}

void WriteScriptSectionHeader(char *name) {
    char ch[10];
    ch[1] = 0;
    ch[0] = '[';
    SafeWriteString(scripthandle, ch);
    SafeWriteString(scripthandle, name);
    ch[0] = ']';
    SafeWriteString(scripthandle, ch);
    ch[0] = '\n';
    SafeWriteString(scripthandle, ch);
}

void WriteScript(char *str) {
    SafeWriteString(scripthandle, str);
}

void WriteScriptRaw(char *entryname, char *entryvalue) {
    char ch[10];
    ch[1] = 0;
    SafeWriteString(scripthandle, entryname);
    ch[0] = ' ';
    ch[1] = '=';
    ch[2] = ' ';
    ch[3] = 0;
    SafeWriteString(scripthandle, ch);
    SafeWriteString(scripthandle, entryvalue);
    ch[0] = '\n';
    ch[1] = 0;
    SafeWriteString(scripthandle, ch);
}

void WriteScriptString(char *entryname, char *string) {
    char text[80];
    char ch[10];
    ch[0] = '"';
    ch[1] = 0;
    strcpy(text, ch);
    if (string) {
        strcat(text, string);
    }
    strcat(text, ch);
    WriteScriptRaw(entryname, text);
}

void WriteScriptDoubleString(char *entryname, char *string1, char *string2) {
    char text[80];
    char ch[10];
    ch[0] = '"';
    ch[1] = 0;
    strcpy(text, ch);
    if (string1) {
        strcat(text, string1);
    }
    strcat(text, ch);
    strcat(text, " ");
    strcat(text, ch);
    if (string2) {
        strcat(text, string2);
    }
    strcat(text, ch);
    WriteScriptRaw(entryname, text);
}

void WriteScriptNumber(char *entryname, long number, int hex, int blank) {
    char text[80];
    char num[20];
    if (blank) {
        text[0] = '~';
        text[1] = 0;
    } else if (hex) {
        num[0] = '0';
        num[1] = 'x';
        num[2] = 0;
        strcpy(text, num);
        _ltoa(number, num, 16);
        strcat(text, num);
    } else {
        _ltoa(number, num, 10);
        strcpy(text, num);
    }
    WriteScriptRaw(entryname, text);
}

void GetSpecificToken(const char *tok) {
    do {
        GetToken(1, 0);
    } while (strcmp(token, tok) != 0);
}

void GetInteger(int *val, int crossline) {
    GetToken(crossline, 0);
    *val = atoi(token);
}

void GetDouble(double *val, int crossline) {
    GetToken(crossline, 0);
    *val = strtod(token, 0);
}

int CountLinesInFile(void) {
    int count = 0;
    ResetScript();
    while (TokenAvailable(1)) {
        GetToken(1, 1);
        count++;
    }
    ResetScript();
    return count;
}
