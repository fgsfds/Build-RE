extern double modf(double, double *);

double floor(double x)
{
    double whole;

    if (modf(x, &whole) < 0.0)
        whole -= 1.0;
    return whole;
}
