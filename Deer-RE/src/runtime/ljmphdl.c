/* The longjmp hook initially leaves the saved stack alone. */
typedef void JumpHandler(void *);
#pragma aux JumpHandler parm [eax] modify exact [eax];

static void default_handler(void *stack)
{
    (void)stack;
}

JumpHandler *__longjmp_handler = default_handler;
