/* Install harmless defaults until x87 discovery supplies the real callbacks. */
typedef void SpawnHook(void *);
#pragma aux SpawnHook parm [eax] modify exact [eax];

static void _do_nothing(void *state)
{
    (void)state;
}

SpawnHook *__Save8087 = _do_nothing;
SpawnHook *__Rest8087 = _do_nothing;
