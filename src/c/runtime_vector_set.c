/* The runtime accepts the vector number in AL and its address in CX:EBX. */
typedef void __far *vector_address;
extern void lot7p_runtime_set_interrupt_vector(unsigned, vector_address);
#pragma aux lot7p_runtime_set_interrupt_vector parm [eax] [ebx ecx] modify exact [eax ecx]
void lot7p_runtime_vector_set(unsigned vector, vector_address handler);
#pragma aux lot7p_runtime_vector_set parm [eax] [ebx ecx] modify exact [eax ecx]
void lot7p_runtime_vector_set(unsigned vector, vector_address handler)
{
    lot7p_runtime_set_interrupt_vector(vector, handler);
}
