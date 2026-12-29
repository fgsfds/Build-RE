#include "MCTEXT.H"

char mc_text_invalid_selector[] = "Invalid selector";
char mc_text_hex_value[] = "%08X";
char mc_text_exception_source[] = "XXDEF.C";
char mc_text_eax_ebx_ecx[] = "    EAX = %08X   EBX = %08X   ECX = %08X";
char mc_text_edx_esi_edi[] = "    EDX = %08X   ESI = %08X   EDI = %08X";
char mc_text_eip_esp_ebp[] = "    EIP = %08X   ESP = %08X   EBP = %08X";
char mc_text_cs[] = "    CS = %04X  \t[Limit: %s]";
char mc_text_ds[] = "    DS = %04X  \t[Limit: %s]";
char mc_text_es[] = "    ES = %04X  \t[Limit: %s]";
char mc_text_fs[] = "    FS = %04X  \t[Limit: %s]";
char mc_text_gs[] = "    GS = %04X  \t[Limit: %s]";
char mc_text_ss[] = "    SS = %04X  \t[Limit: %s]";
char mc_text_flags[] = "    Flags: O=%d  D=%d  I=%d  T=%d  S=%d  Z=%d  A=%d  P=%d  C=%d";
char mc_text_exception_begin[] =
    "----------------------------------------------------------------------------";
char mc_text_exception[] = "MemCheck detected an EXCEPTION at %04X:%08X.  Error code: %04Xh";
char mc_text_fault_address[] = ">>>>> CS:IP %04X:%08X";
char mc_text_at[] = "at";
char mc_text_after[] = "after";
char mc_text_fault_location[] = "    Exception occurred %s %s(%u).";
char mc_text_trace_title[] = "Trace leading to processor exception";
char mc_text_exception_end[] =
    "----------------------------------------------------------------------------";
char mc_text_chained[] = "\nChaining to default exception handler... \n";
char mc_text_exception_line[7] = "%s\n";
