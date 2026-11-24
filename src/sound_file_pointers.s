# Reconstructed 2026-11-24 from LoadFX_ and Watcom debug/LE records.
# Each pointer binds a named sound basename in Object 3.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
_SoundFiles:
    .long sound_file_spl_big
    .long sound_file_spl_smal
    .long sound_file_bubble_l
    .long sound_file_grn_drop
    .long sound_file_p_click
    .long sound_file_grn_roll
    .long sound_file_cosprite
    .long sound_file_m_chant0
    .long sound_file_anu_icu
    .long sound_file_item_reg
    .long sound_file_item_spe
    .long sound_file_item_key
    .long sound_file_torch_on
    .long sound_file_jon_bnst
    .long sound_file_jon_gasp
    .long sound_file_jon_land
    .long sound_file_jon_gags
    .long sound_file_jon_fall
    .long sound_file_jon_drwn
    .long sound_file_jon_air1
    .long sound_file_jon_glp1
    .long sound_file_jon_bbwl
    .long sound_file_jon_pois
    .long sound_file_amb_ston
    .long sound_file_cat_icu
    .long sound_file_bubble_h
    .long sound_file_set_land
    .long sound_file_jon_hlnd
    .long sound_file_jon_laf2
    .long sound_file_spi_jump
    .long sound_file_jon_scub
    .long sound_file_item_use
    .long sound_file_tr_arrow
    .long sound_file_swi_foot
    .long sound_file_swi_ston
    .long sound_file_swi_wtr1
    .long sound_file_tr_fire
    .long sound_file_m_skull5
    .long sound_file_spi_atak
    .long sound_file_anu_hit
    .long sound_file_fishdies
    .long sound_file_scrp_icu
    .long sound_file_jon_wade
    .long sound_file_amb_watr
    .long sound_file_tele_1
    .long sound_file_wasp_stg
    .long sound_file_res
    .long sound_file_drum4
    .long sound_file_rex_icu
    .long sound_file_m_hits_u
    .long sound_file_q_tail
.if SOUND_FILES_SEPTEMBER
    .long sound_file_dr_alin1
.else
    .long sound_file_vatr_mov
.endif
    .long sound_file_jon_hit3
    .long sound_file_jon_t_2
    .long sound_file_jon_t_1
    .long sound_file_jon_t_5
    .long sound_file_jon_t_6
    .long sound_file_jon_t_8
    .long sound_file_jon_t_4
    .long sound_file_rasprit1
    .long sound_file_jon_fdie
    .long sound_file_wijaf1
    .long sound_file_ship_1
    .long sound_file_saw_on
    .long sound_file_ra_on
    .long sound_file_amb_ston
    .long sound_file_vatr_stp
    .long sound_file_mana1
    .long sound_file_mana2
    .long sound_file_ammo
    .long sound_file_pot_pc1
    .long sound_file_pot_pc2
    .long sound_file_weapon
    .long sound_file_alarm
    .long sound_file_tick1
    .long sound_file_scrp_zap
.if SOUND_FILES_SEPTEMBER == 0
    .long sound_file_jon_t_3
    .long sound_file_jon_laf1
    .long sound_file_blasted
    .long sound_file_jon_air2
.endif
ps_module_end:
