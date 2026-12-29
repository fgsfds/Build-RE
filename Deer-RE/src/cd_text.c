/* The DOS drive check reads these six strings at dword boundaries. */
#include "CDROM.H"

char cd_name[16] = "\\redneck.dlm";
char cd_prompt1[16] = "\nCD Not found.\n";
char cd_prompt2[56] = "Please insert the Redneck Deer Huntin' (tm) CD in your\n";
char cd_prompt3[36] = "CD-ROM drive before you begin.\n\n";
char cd_prompt4[24] = "Press any key to quit.\n";
char cd_prompt_end[4] = "\n";
