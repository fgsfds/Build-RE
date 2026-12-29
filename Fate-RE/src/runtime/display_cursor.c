extern short _CursState;

short _displaycursor(short enable)
{
    short previous = _CursState;
    _CursState = enable;
    return previous;
}
