#include "MCTEXT.H"

char mc_text_hook_reentry[56] = "MemCheck sez: entered critical section hook twice!!!";
char mc_text_insert_error[] = "tree insert failed!";
char mc_text_delete_error[] = "tree delete failed!";
char mc_text_file_line[] = "%s(%u)";
char mc_text_startup[] = "startup";
char mc_text_context[] = "%s %s %s";
char mc_text_record[] = "%s %s %s, size=%lu, 0x%p, #%lu";
char mc_text_user_pointer[] = "User ptr found by VerifyF!";
char mc_text_real_pointer[] = "Real ptr found by VerifyF";
