/* Adapted from Fate-RE's spawn_defaults.c. The x87 setup replaces these hooks. */
static void _do_nothing(void *state)
{
    (void)state;
}

void (*__Save8087)(void *) = _do_nothing;
void (*__Rest8087)(void *) = _do_nothing;
