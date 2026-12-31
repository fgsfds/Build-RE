; Each intercepted service owns a unique map address. The harness
; supplies the calling convention at that address.
.386
.model flat
.code
public absolute_int_
absolute_int_:
    int 3
    ret
public absolute_long_
absolute_long_:
    int 3
    ret
public cansee_
cansee_:
    int 3
    ret 16
public change_sprite_sector_
change_sprite_sector_:
    int 3
    ret
public clipmove_
clipmove_:
    int 3
    ret 24
public draw_tile_
draw_tile_:
    int 3
    ret 32
public getangle_
getangle_:
    int 3
    ret
public inventory_absolute_
inventory_absolute_:
    int 3
    ret
public inventory_check_grid_cell_
inventory_check_grid_cell_:
    int 3
    ret
public inventory_choose_highlight_
inventory_choose_highlight_:
    int 3
    ret
public inventory_cursor_draw_
inventory_cursor_draw_:
    int 3
    ret
public inventory_highlight_group_check_
inventory_highlight_group_check_:
    int 3
    ret
public inventory_loop_column_check_
inventory_loop_column_check_:
    int 3
    ret
public inventory_loop_row_check_
inventory_loop_row_check_:
    int 3
    ret
public inventory_ordinary_cell_
inventory_ordinary_cell_:
    int 3
    ret
public inventory_start_grid_row_
inventory_start_grid_row_:
    int 3
    ret
public inventory_start_highlight_group_
inventory_start_highlight_group_:
    int 3
    ret
public play_sound_
play_sound_:
    int 3
    ret
public random_value_
random_value_:
    int 3
    ret
public rotatesprite_
rotatesprite_:
    int 3
    ret
public select_item_
select_item_:
    int 3
    ret
public updatesector_
updatesector_:
    int 3
    ret
end
