/* Level modification and status strings. Distinct callers keep separate copies. */
#include "levmods.h"

#pragma data_seg("_DATA", "DATA")
const char restore_extension[] = ".G%.2i";
const Prefix restore_copy_prefix = {"COPY "};
const char restore_space[] = " ";
const char restore_mod_extension[] = ".mod";
const char restore_copy_options[] = " /Y >sys.log";
const char restore_copy_error[39] = "SAVE_ENV(): SYSTEM CALL RETURNED %d";

const char save_extension[] = ".G%.2i";
const Prefix save_copy_prefix = {"COPY "};
const char save_mod_extension_and_space[] = ".mod ";
const char save_copy_options[] = " /Y >sys.log";
const char save_copy_error[] = "SAVE_ENV(): SYSTEM CALL RETURNED %d";
const char number_format[] = "%3d";
const char invalid_difficulty_message[] = "diff_level is 0";
#pragma data_seg()
