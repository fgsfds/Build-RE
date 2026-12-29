/* Watcom's 32-bit integer magnitude wraps at the most negative value. */
int abs(int x) {
    if (x < 0) x = (int)(0U - (unsigned)x);
    return x;
}
