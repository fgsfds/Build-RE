/* The exact image keeps these arrays at separate addresses. Each weapon
 * saves the ceilings for up to 1,024 sectors while tracing its shot. */
#include "TROPHY.H"

void *log_file;
struct hit_record hits[20];
long shotgun_saved_ceiling[1024];
long rifle_saved_ceiling[1024];
long pistol_saved_ceiling[1024];
