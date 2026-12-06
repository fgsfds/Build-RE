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

extern char *scriptbuffer;
extern char *script_p;
extern int scriptline;
extern int tokenready;
extern int scriptsaveactive;
extern int scripthandle;
extern char token[];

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
