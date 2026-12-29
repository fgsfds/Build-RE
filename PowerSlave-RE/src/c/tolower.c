/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
/* The DOS runtime folds ASCII uppercase and passes other integers through. */
int tolower(int character)
{
    if (character >= 'A' && character <= 'Z')
        character += 'a' - 'A';
    return character;
}

int _tolower(int ch)
{
    return tolower(ch);
}
