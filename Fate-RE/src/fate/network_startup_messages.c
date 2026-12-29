/* IPX and conventional memory allocation report separate failures. */
#pragma data_seg("_DATA", "DATA")
const char ipx_missing_error[] = "IPX driver not found\n";
const char ipx_socket_error[] = "Socket could not be opened\n";
char ipx_allocation_error[] = "Can't allocate memory for IPX\n";
char conventional_memory_error[39] = "Can't allocate conventional memory.\n";
#pragma data_seg()
