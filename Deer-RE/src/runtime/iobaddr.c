#include "rtstream.h"

RuntimeStream *__get_std_stream(unsigned index)
{
    if (index > 5)
        return 0;
    return &__iob[index];
}
