#include "matherr.h"
#include "stream.h"

extern struct stream lot7p_standard_streams[20];
extern const char *lot7p_error_messages[7];
extern const char lot7p_in_text[5];
extern int (*lot7p_math_handler)(struct math_error *);
int lot7p_put_string(const char *, struct stream *);
int lot7p_write_text_byte(int, struct stream *);
void lot7p_domain_errno(void);
void lot7p_range_errno(void);

double lot7p_math_error_callback(struct math_error *error)
{
    if (!lot7p_math_handler(error)) {
        lot7p_put_string(lot7p_error_messages[error->type], &lot7p_standard_streams[2]);
        lot7p_put_string(lot7p_in_text, &lot7p_standard_streams[2]);
        lot7p_put_string(error->name, &lot7p_standard_streams[2]);
        lot7p_write_text_byte('\n', &lot7p_standard_streams[2]);
        if (error->type == DOMAIN)
            lot7p_domain_errno();
        else
            lot7p_range_errno();
    }
    return error->result;
}
