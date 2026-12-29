#pragma aux issue_print_screen =\
	"int 5"\
	modify exact []

void printscreeninterrupt(void)
{
	issue_print_screen();
}
