#include "SCOPE.H"

void initialize_hunt_scope(void)
{
    scope_width = tile_width[7050];
    scope_height = tile_height[7050];
    if (!tile_data[7050])
        allocate_tile(7050, scope_width, scope_height);
}
