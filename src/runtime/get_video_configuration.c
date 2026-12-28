struct video_configuration {
    short pixel_width, pixel_height;
    short text_columns, text_rows;
    short palette_size, bits_per_pixel;
    short page_count, mode, adapter_class, monitor_class, memory_kib;
};
extern struct video_configuration pixel_width;
extern void initialize_graphics_once(void);
#pragma aux initialize_graphics_once modify exact [eax];

/* The small-model structure copy uses ES. Only EAX may change on return,
 * so Watcom saves the caller's selector around the entire operation. */
struct video_configuration *get_video_configuration(struct video_configuration *config);
#pragma aux get_video_configuration modify exact [eax];

struct video_configuration *get_video_configuration(struct video_configuration *config)
{
    initialize_graphics_once();
    *config = pixel_width;
    return config;
}
