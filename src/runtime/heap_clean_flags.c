/* Preserve the far flag before the near flag in BSS. */
#pragma aux far_heap_clean "___fheap_clean";
unsigned char __nheap_clean, far_heap_clean;
