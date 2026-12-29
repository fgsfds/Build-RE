extern double strtod(const char *, char **);

void __cnvs2d(const char *text, double *result)
{
    double x = strtod(text, 0);
    *result = x;
}
