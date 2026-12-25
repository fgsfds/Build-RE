typedef struct RuntimeDivision {
    int quot;
    int rem;
} RuntimeDivision;

RuntimeDivision div(int numerator, int denominator)
{
    RuntimeDivision result;
    result.quot = numerator / denominator;
    result.rem = numerator % denominator;
    return result;
}
