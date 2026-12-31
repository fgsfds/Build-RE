/* Link-only test. Every boundary must keep its own address even though
 * all ten functions have identical bodies. The trailing one-byte count
 * keeps the final pointer fully stored in the LE file. This packed
 * table belongs only to the link test. */

void audio_empty_range_stub_64cfc(void);
void audio_backend_region_start(void);
void audio_empty_range_stub_66b74(void);
void audio_empty_range_stub_67005(void);
void audio_input_region_start(void);
void audio_input_region_end(void);
void audio_output_region_start(void);
void audio_output_region_end(void);
void timer_vector_noop(void);
void audio_helper_region_end(void);

struct audio_boundaries {
    void (*entry[10])(void);
    unsigned char count;
};

struct audio_boundaries audio_boundaries = {
    {
        audio_empty_range_stub_64cfc,
        audio_backend_region_start,
        audio_empty_range_stub_66b74,
        audio_empty_range_stub_67005,
        audio_input_region_start,
        audio_input_region_end,
        audio_output_region_start,
        audio_output_region_end,
        timer_vector_noop,
        audio_helper_region_end
    },
    10
};
