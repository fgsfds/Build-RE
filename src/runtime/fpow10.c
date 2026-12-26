/* Ten bytes per entry in Watcom's decimal scale table. */
struct {
    unsigned short exponent;
    double factor;
} const _BigPow10Table[] = {
    {216, 1e216}, {108, 1e108}, {54, 1e54}, {27, 1e27},
    {14, 1e14}, {8, 1e8}, {4, 1e4}, {1, 1e1}
};
