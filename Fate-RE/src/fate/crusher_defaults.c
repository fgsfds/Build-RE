/* Only the first byte of the view state is read by the kick routine. */
long dispatch_crush_silent = 0;
unsigned char crush_view_kick = 0;
unsigned char crush_view_reserved[11] = {0};
