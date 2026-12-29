/* The default allocation failure handler declines a retry. */
unsigned __nmemneed(unsigned requested)
{
    (void)requested;
    return 0;
}
