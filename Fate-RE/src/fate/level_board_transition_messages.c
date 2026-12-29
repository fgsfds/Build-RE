/* Saving and discarding a level use distinct copies of the same diagnostic. */
#pragma data_seg("_DATA", "DATA")
const char save_error[36] = "\n SAVEOLD(): Found Inconsistency!\n";
const char discard_error[36] = "\n SAVEOLD(): Found Inconsistency!\n";
const char mod_extension[8] = ".MOD";
#pragma data_seg()
