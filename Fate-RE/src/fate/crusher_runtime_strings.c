/* Entry, trigger and walk-in checks each need their own message address. */
#pragma data_seg("_DATA", "DATA")
const char crush_invalid_sector_text[] = "is_crushsector: invalid sector";
const char crush_invalid_bank_text[] = "clearcrushsector: out of range";
const char crush_init_invalid_text[] = "ini_crushsectors: out of range";
const char crush_init_limit_text[] = "ini_crushsectors: exceeded limit";
const char dispatch_invalid_bank[] = "strt_crushsectors: out of range";
const char dispatch_disabled_bank[] = "strt_crushsectors: not initialized";
const char lookup_invalid_bank[] = "getcsindx: out of range";
const char lookup_disabled_bank[] = "getcsindx: not initialized";

const char crusher_bad_sector[] = "checkforplayersquish: invalid sector";
const char crusher_null_record[] = "checkforplayersquish: NULL csinfo";
const char crushed_sprite_bad_sector[] = "checkforspritesquish: invalid sector";
const char crushed_sprite_null_record[] = "checkforspritequish: NULL csinfo";
const char null_crusher_sound[] = "crushsectorsound: bad cs ptr";
const char crusher_index_error[] = "entr_crushsector: out of range";
const char crusher_inactive_error[] = "crushsectors_walkintrigger: not initialized";
const char crusher_sector_error[] = "entr_crushsector: invalid sector";
const char crusher_lookup_error[] = "crushsector_walkintrigger: csindx not found";
const char trigger_bad_bank[] = "trg_crushsector: out of range";
const char trigger_inactive_bank[] = "crushsectors_walkintrigger: not initialized";
const char trigger_bad_sector[] = "trg_crushsector: invalid sector";
const char trigger_bad_entry[] = "crushsector_walkintrigger: csindx not found";
const char crusher_update_bad_bank[] = "ud_crushsector: out of range";
const char crusher_update_disabled[] = "updatecrushsectors: not initialized";
const char crusher_update_bad_sector[] = "updatesectors: bad sectnum";

const char activate_bad_bank[] = "op_crushsector: out of range";
const char activate_disabled[] = "op_crushsector: not initialized";
const char activate_bad_sector[] = "op_crushsector: invalid sector";
const char activate_bad_slot[36] = "op_crushsector: csindx not found";

const char invalid_flatten_sector[] = "flattensprite:spr has bad sectnum";
const char invalid_crush_sprite[22] = "crushspr: bad sprnum";
#pragma data_seg()
