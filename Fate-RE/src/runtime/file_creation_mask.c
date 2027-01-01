#ifdef FATE_CRT_MEMBER
#pragma aux file_creation_mask "___umaskval";
#endif

/* Access mask applied by the DOS open routine. */
unsigned file_creation_mask = 0;
