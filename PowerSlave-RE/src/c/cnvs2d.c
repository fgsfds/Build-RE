/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
extern double strtod(const char *, char **);

void __cnvs2d(const char *text, double *result)
{
    double x = strtod(text, 0);
    *result = x;
}
