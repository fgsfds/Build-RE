/* Watcom shares the store between both math errors and the general setter. */
enum { EDOM = 13, ERANGE = 14 };

int *lot7p_errno_address(void);
void lot7p_set_error_number(int);

void lot7p_domain_errno(void)
{
    lot7p_set_error_number(EDOM);
}

void lot7p_range_errno(void)
{
    lot7p_set_error_number(ERANGE);
}

void lot7p_set_error_number(int number)
{
    *lot7p_errno_address() = number;
}
