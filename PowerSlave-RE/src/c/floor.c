/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
extern double modf(double, double *);

double floor(double x)
{
    double whole;

    if (modf(x, &whole) < 0.0)
        whole -= 1.0;
    return whole;
}
