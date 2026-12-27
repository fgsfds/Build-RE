#include <string.h>
#include <stdarg.h>
#pragma intrinsic(strlen, strcpy, strcat)

extern void SafeClose(int handle);
extern void SafeWrite(int handle, void *buffer, long count);
extern int GetToken(int crossline, int a2);
extern int atoi(const char *s);
extern double strtod(const char *s, char **endptr);
extern int TokenAvailable(int crossline);
extern int vsprintf(char *buf, const char *fmt, va_list ap);

extern void Error(const char *fmt, ...);
extern int SafeOpenWrite(const char *filename, int filetype);
extern void SafeFree(void *ptr);
extern unsigned char *ReadScriptRaw(char *sectionname, char *entryname);
extern int sscanf(const char *str, const char *fmt, ...);

extern char *scriptbuffer;
extern char *script_p;
extern char *scriptend_p;
extern int scriptline;
extern int tokenready;
extern int scriptsaveactive;
extern int scripthandle;
extern char token[];

typedef struct ScriptEntry_t {
    char *name;
    char *value;
    struct ScriptEntry_t *nextentry;
    struct ScriptEntry_t *preventry;
} ScriptEntry_t;

typedef struct ScriptSection_t {
    char *name;
    ScriptEntry_t *entries;
    struct ScriptSection_t *nextsection;
    struct ScriptSection_t *prevsection;
} ScriptSection_t;
extern ScriptSection_t *script;
extern ScriptSection_t *currentsection;
extern int ScriptGrabbed;
extern void FreeScript(void);
extern void *_nmalloc(unsigned int size);
extern void *SafeMalloc(long size);
extern char *_ltoa(long value, char *buf, int radix);

void ResetScript(void) {
    script_p = scriptbuffer;
    scriptline = 1;
    tokenready = 0;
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

void WriteScriptComment(const char *comment) {
    char ch[2];
    ch[0] = ';';
    ch[1] = 0;
    SafeWrite(scripthandle, ch, strlen(ch));
    SafeWrite(scripthandle, (void *)comment, strlen(comment));
    ch[0] = '\n';
    SafeWrite(scripthandle, ch, strlen(ch));
}

void WriteScriptMultiComment(const char *fmt, ...) {
    char text[200];
    char ch[2];
    va_list ap;
    va_start(ap, fmt);
    vsprintf(text, fmt, ap);
    va_end(ap);
    ch[0] = ';';
    ch[1] = 0;
    SafeWrite(scripthandle, ch, strlen(ch));
    SafeWrite(scripthandle, text, strlen(text));
    if (text[strlen(text) - 1] != '\n') {
        ch[0] = '\n';
        SafeWrite(scripthandle, ch, strlen(ch));
    }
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

void UnGetToken(void) {
    tokenready = 1;
}

void CheckParseOverflow(void) {
    if (script_p >= scriptend_p) {
        Error("End of script reached prematurely\n");
    }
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

ScriptEntry_t *EntryExists(ScriptSection_t *section, char *entryname) {
    ScriptEntry_t *node;
    for (node = section->entries->nextentry; node != section->entries; node = node->nextentry) {
        if (stricmp(entryname, node->name) == 0) {
            return node;
        }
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
