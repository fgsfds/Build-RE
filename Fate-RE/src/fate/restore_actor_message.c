/* The actor error and newline each have their own dword-aligned address. */
#pragma data_seg("_DATA", "DATA")
const char restore_actor_sector_error[44] = "SPAWNITO:BAD PT SECT! ITO#%d  X=%ld, Y=%ld";
const char error_newline[4] = "\n";
#pragma data_seg()
