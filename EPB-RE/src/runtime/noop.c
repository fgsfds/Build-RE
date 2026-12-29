/* Default x87 callbacks from Deer-RE 15ef119 via Fate-RE.
 * The startup detector replaces both hooks when hardware is present. */
static void _do_nothing(void *state)
{
    (void)state;
}

void (*__Save8087)(void *) = _do_nothing;
void (*__Rest8087)(void *) = _do_nothing;
