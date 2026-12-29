#ifndef FATE_OBJSEQ_H
#define FATE_OBJSEQ_H

#pragma pack(1)
struct SequenceDebris {
    short type, spread, speed, mark;
};

typedef struct {
    short start, end, final, next;
    struct SequenceDebris debris[12];
    short sounds[8];
} ObjectSequenceDefinition;
#pragma pack()

typedef char object_sequence_stride[(sizeof(ObjectSequenceDefinition) == 120) ? 1 : -1];
extern ObjectSequenceDefinition object_sequence_definitions[];

void init_object_sequences(void);

#endif
