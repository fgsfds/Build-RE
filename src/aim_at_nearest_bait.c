#include "HUNT.H"
#include "HUNTABS.H"

extern const char bait_source_label[], bait_candidate_label[], bait_pointer_label[],
    bait_selected_label[];

void aim_at_nearest_bait(short source)
{
    long i, distance, decoy_distance, next;
    short selected;
    check_sprite(source, bait_source_label);
    distance = 76800;
    check_sprite_pointer(&sprites[source], bait_pointer_label);
    selected = -1;
    for (i = headspritestat[811]; i >= 0; i = next) {
        next = nextspritestat[i];
        check_sprite((short)i, bait_candidate_label);
        if (sprites[i].extra > 0) {
            if (sprites[i].picnum == 7073 && is_upwind_of_sprite(source, (short)i)) {
                long scent_distance = klabs(sprites[source].x - sprites[i].x) +
                                      klabs(sprites[source].y - sprites[i].y);
                if (scent_distance < distance) {
                    distance = scent_distance;
                    selected = i;
                }
            } else if (sprites[i].picnum == 7072) {
                if ((hunt_random() & 255) > 32) {
                    decoy_distance = klabs(sprites[source].x - sprites[i].x) +
                                     klabs(sprites[source].y - sprites[i].y);
                    if (decoy_distance < distance) {
                        distance = decoy_distance;
                        selected = i;
                    }
                }
            } else {
                long other_distance = klabs(sprites[source].x - sprites[i].x) +
                                      klabs(sprites[source].y - sprites[i].y);
                if (other_distance < distance) {
                    distance = other_distance;
                    selected = i;
                }
            }
        }
    }
    if (distance < 76800 && selected != -1) {
        short angle;
        check_sprite(selected, bait_selected_label);
        angle = get_angle(sprites[selected].x - sprites[source].x,
                          sprites[selected].y - sprites[source].y) &
                2047;
        sprites[source].ang = angle;
    } else
        sprites[source].ang = hunt_random() & 2047;
}
