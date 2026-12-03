extern void WAD_InitMultipleFiles(const char **filenames);

extern long numlumps;

void WAD_InitFile(const char *filename) {
    const char *names[2];
    names[0] = filename;
    names[1] = 0;
    WAD_InitMultipleFiles(names);
}

long WAD_NumLumps(void) {
    return numlumps;
}
