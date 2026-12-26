/* make_temp_name reads the runtime seed by value before formatting it. */
extern unsigned long lot7p_temp_seed_value;
typedef char temp_seed_model[sizeof(unsigned long) == 4 ? 1 : -1];

unsigned long lot7p_temp_name_seed(void)
{
    return lot7p_temp_seed_value;
}
