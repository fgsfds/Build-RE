/* SPDX-License-Identifier: GPL-2.0-or-later
 * Adapted from LL_AddNode and LL_RemoveNode in Apogee LL_MAN.C by James R. Dose.
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's packed link words and public names.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

#pragma pack(1)
struct lot7p_link_word { void *value; };
#pragma pack()
struct link_alignment { unsigned char prefix; struct lot7p_link_word word; };
typedef char link_model[(sizeof(struct lot7p_link_word) == 4 && sizeof(int) == 4 &&
                         sizeof(struct link_alignment) == 5) ? 1 : -1];

/* The two byte offsets apply to every node. A neighbor or endpoint store
 * may change a link read by the other half of the operation. */
#define LINK(node, offset) \
    (((struct lot7p_link_word *)((unsigned char *)(node) + (offset)))->value)

void lot7p_list_insert(void *item, struct lot7p_link_word *head,
                       struct lot7p_link_word *tail, int next, int prev)
{
    LINK(item, prev) = 0;
    LINK(item, next) = head->value;
    if (head->value)
        LINK(head->value, prev) = item;
    else
        tail->value = item;
    head->value = item;
}

void lot7p_list_remove(void *item, struct lot7p_link_word *head,
                       struct lot7p_link_word *tail, int next, int prev)
{
    if (LINK(item, prev) == 0)
        head->value = LINK(item, next);
    else
        LINK(LINK(item, prev), next) = LINK(item, next);

    if (LINK(item, next) == 0)
        tail->value = LINK(item, prev);
    else
        LINK(LINK(item, next), prev) = LINK(item, prev);

    LINK(item, next) = 0;
    LINK(item, prev) = 0;
}
