#include <string.h>

extern void SafeClose(int handle);
extern void SafeWrite(int handle, void *buffer, long count);
extern int GetToken(int crossline, int a2);
extern int atoi(const char *s);
extern double strtod(const char *s, char **endptr);
extern int TokenAvailable(int crossline);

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
