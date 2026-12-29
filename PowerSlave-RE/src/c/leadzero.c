/* Watcom math runtime adapted from Deer-RE 1a00edd.
 * See docs/C-RESTORATION-PROGRESS.md for the release profiles. */
int __HasLeadingZero(const double *value)
{
    double x = *value;
    if (x > -1.0 && x < 1.0)
        return 1;
    return 0;
}
