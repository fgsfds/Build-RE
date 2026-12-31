int toupper(int ch)
{
    if (ch >= 'a' && ch <= 'z')
        ch -= 'a' - 'A';
    return ch;
}

#ifdef FATE_CRT_MEMBER
int _toupper(int ch)
{
    return toupper(ch);
}
#endif
