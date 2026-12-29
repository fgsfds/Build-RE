typedef struct {
    int x, y, z;
    unsigned char rest[32];
} SoundSprite;

typedef char SpriteWidthCheck[sizeof(SoundSprite) == 44 ? 1 : -1];

extern SoundSprite sprite[4096];
extern int play_xyz(int sound, int owner, int x, int y, int z);

/* The caller supplies a valid sprite index. The unsigned comparison
 * rejects negative sample IDs as well as IDs past the end of the bank. */
int play_sprite_sound(short sound, short owner)
{
    if ((unsigned short)sound >= 450)
        return -1;
    return play_xyz(sound, owner, sprite[owner].x, sprite[owner].y, sprite[owner].z);
}
