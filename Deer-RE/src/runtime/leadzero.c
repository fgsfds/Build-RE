int __HasLeadingZero(const double *value)
{
    double x = *value;
    if (x > -1.0 && x < 1.0)
        return 1;
    return 0;
}
