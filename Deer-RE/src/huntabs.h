#ifndef RDH_HUNTABS_H
#define RDH_HUNTABS_H

/* Build klabs, as used by the overhead map. See src/build/pragmas.h. */
long klabs(long);
#pragma aux klabs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax] modify exact [eax];

#endif
