#include <string.h>
#include <stdarg.h>
#pragma intrinsic(strlen)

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

typedef struct ScriptEntry {
    char *name;
    char *value;
    struct ScriptEntry *nextentry;
    struct ScriptEntry *preventry;
} ScriptEntry;

typedef struct ScriptSection {
    char *name;
    ScriptEntry *entries;
    struct ScriptSection *nextsection;
    struct ScriptSection *prevsection;
} ScriptSection;
extern ScriptSection *script;
extern ScriptSection *currentsection;
extern int ScriptGrabbed;
extern void FreeScript(void);
extern void *_nmalloc(unsigned int size);
extern void *SafeMalloc(long size);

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
    script = (ScriptSection *)_nmalloc(16);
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
        Error("Script buffer overflow");
    }
}

ScriptSection *SectionExists(char *sectionname) {
    ScriptSection *node;
    for (node = script->nextsection; node != script; node = node->nextsection) {
        if (stricmp(sectionname, node->name) == 0) {
            return node;
        }
    }
    return 0;
}

ScriptEntry *EntryExists(ScriptSection *section, char *entryname) {
    ScriptEntry *node;
    for (node = section->entries->nextentry; node != section->entries; node = node->nextentry) {
        if (stricmp(entryname, node->name) == 0) {
            return node;
        }
    }
    return 0;
}

void OpenSaveScript(char *filename) {
    if (scriptsaveactive) {
        Error("OpenSaveScript: Script save already active");
    }
    scriptsaveactive = 1;
    scripthandle = SafeOpenWrite(filename, 1);
}

void AddScriptSection(char *sectionname) {
    if (!SectionExists(sectionname)) {
        ScriptSection *section = (ScriptSection *)SafeMalloc(sizeof(ScriptSection));
        section->nextsection = script;
        section->prevsection = script->prevsection;
        script->prevsection->nextsection = section;
        script->prevsection = section;
        section->name = sectionname;
        section->entries = (ScriptEntry *)_nmalloc(sizeof(ScriptEntry));
        section->entries->preventry = section->entries;
        section->entries->nextentry = section->entries;
    }
    currentsection = SectionExists(sectionname);
}

void AddScriptEntry(char *entryname, char *entryvalue) {
    ScriptEntry *entry;
    if (!currentsection) {
        Error("AddScriptEntry: no current section", entryname);
    }
    if (!EntryExists(currentsection, entryname)) {
        entry = (ScriptEntry *)SafeMalloc(sizeof(ScriptEntry));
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
