#include "HANDLES.H"

/* The first word of a handle record is its unsigned key. */
short default_handle_compare(const void *left, const void *right)
{
    const struct handle_record *a = left;
    const struct handle_record *b = right;
    int order;

    if (a->key > b->key)
        order = 1;
    else if (a->key < b->key)
        order = -1;
    else
        order = 0;
    return order;
}
