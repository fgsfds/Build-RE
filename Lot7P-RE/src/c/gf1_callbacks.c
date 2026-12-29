/* Three paired selectors, the two timer slots and three single callbacks.
   Reload EDX when the first installation fails and we retry the other slot. */
extern volatile unsigned lot7p_voice_callback_words[11];
extern int lot7p_set_voice_callback(volatile unsigned *, unsigned);
#pragma aux lot7p_set_voice_callback parm [eax] [edx] value [eax] modify exact [eax edx]
unsigned voice_callback_edx(unsigned);
#pragma aux voice_callback_edx = parm [edx] value [edx] modify exact []
typedef char callback_word_model[(sizeof(unsigned) == 4 && sizeof(void *) == 4) ? 1 : -1];
extern int lot7p_set_voice_callback_alternate(volatile unsigned *, unsigned);
#pragma aux lot7p_set_voice_callback_alternate parm [eax] [edx] value [eax] modify exact [eax]

int lot7p_voice_support_355dc(unsigned callback)
{
    int result = lot7p_set_voice_callback(&lot7p_voice_callback_words[1], voice_callback_edx(callback));
    if (result != 0) {
        result = lot7p_set_voice_callback(&lot7p_voice_callback_words[2], callback);
        if (result != 0) {
            result = 8;
            goto done;
        }
    }
    result = 0;
done:
    return result;
}

int lot7p_voice_support_35614(unsigned callback)
{
    int result = lot7p_set_voice_callback(&lot7p_voice_callback_words[3], voice_callback_edx(callback));
    if (result != 0) {
        result = lot7p_set_voice_callback(&lot7p_voice_callback_words[4], callback);
        if (result != 0) {
            result = 8;
            goto done;
        }
    }
    result = 0;
done:
    return result;
}

int lot7p_voice_support_3564c(unsigned callback)
{
    int result = lot7p_set_voice_callback(&lot7p_voice_callback_words[5], voice_callback_edx(callback));
    if (result != 0) {
        result = lot7p_set_voice_callback(&lot7p_voice_callback_words[6], callback);
        if (result != 0) {
            result = 8;
            goto done;
        }
    }
    result = 0;
done:
    return result;
}

int lot7p_voice_support_35684(unsigned type, unsigned callback)
{
    if (type == 1) {
        if (lot7p_set_voice_callback_alternate(&lot7p_voice_callback_words[7], callback) == 0)
            return 0;
        return 8;
    }
    if (type == 2) {
        if (lot7p_set_voice_callback_alternate(&lot7p_voice_callback_words[8], callback) == 0)
            return 0;
        return 8;
    }
    return 13;
}

int lot7p_voice_support_356c8(unsigned callback)
{
    int result = lot7p_set_voice_callback_alternate(&lot7p_voice_callback_words[10], callback);
    if (result != 0)
        result = 8;
    return result;
}

int lot7p_voice_support_356e8(unsigned callback)
{
    int result = lot7p_set_voice_callback_alternate(&lot7p_voice_callback_words[9], callback);
    if (result != 0)
        result = 8;
    return result;
}

int lot7p_voice_support_35708(unsigned callback)
{
    int result = lot7p_set_voice_callback_alternate(&lot7p_voice_callback_words[0], callback);
    if (result != 0)
        result = 8;
    return result;
}

/* Force the final function alignment. */
void lot7p_callback_slots_end(void) {}
