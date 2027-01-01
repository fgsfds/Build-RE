extern void lot7p_delay_milliseconds(unsigned);

void lot7p_delay_milliseconds_thunk(unsigned milliseconds)
{
    lot7p_delay_milliseconds(milliseconds);
}
