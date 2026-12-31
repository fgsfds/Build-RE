; Sparse uninitialized storage for inventory and path trials. Match the
; demo data offsets so pointers passed between item handling
; and path calls stay comparable. Each BSS contribution starts on
; an aligned boundary and keeps all local public offsets below 64 KiB.
.386
.model flat
.data?

ifdef PD00
    db 8813 dup (?)
public _selection_3_enabled
_selection_3_enabled db 16 dup (?)
public _selection_3_stock
_selection_3_stock db 2419 dup (?)
public _inventory_cursor_x
_inventory_cursor_x db 2 dup (?)
public _inventory_cursor_y
_inventory_cursor_y db 4 dup (?)
public _held_item
_held_item db 4007 dup (?)
public _inventory_grid
_inventory_grid db 627 dup (?)
public _inventory_scroll
_inventory_scroll db 2 dup (?)
public _button_latch
_button_latch db 2 dup (?)
public _item_groups
_item_groups db 61420 dup (?)
endif

ifdef PD01
public _menu_row_height
_menu_row_height db 2132 dup (?)
public _active_player
_active_player db 344796 dup (?)
endif

ifdef PD02
    db 12 dup (?)
public _player_item_mode
_player_item_mode db 37024 dup (?)
public _sprite_actor_index
_sprite_actor_index db 26348 dup (?)
public _selected_item
_selected_item db 8520 dup (?)
endif

ifdef PD03
    db 4 dup (?)
public _actor_z_offset
_actor_z_offset db 6016 dup (?)
public _scroll_step
_scroll_step label byte
public _ticks_per_step
_ticks_per_step db 13646 dup (?)
public _mouse_buttons
_mouse_buttons db 6549 dup (?)
public _scroll_row
_scroll_row db 5 dup (?)
public _occupied_rows
_occupied_rows db 92 dup (?)
public _original_item
_original_item db 2 dup (?)
public _original_column
_original_column db 2 dup (?)
public _original_row
_original_row db 10724 dup (?)
public _avoidance_angle_offset
_avoidance_angle_offset db 1002 dup (?)
public _blocked_steps
_blocked_steps db 501 dup (?)
public _avoidance_steps
_avoidance_steps db 1513345 dup (?)
endif

ifdef PD04
public _tile_height
_tile_height db 65664 dup (?)
endif

ifdef PD05
public _movement_sprites
_movement_sprites db 180224 dup (?)
endif

ifdef PD06
public _sine_table
_sine_table db 312064 dup (?)
endif

ifdef PD07
    db 8 dup (?)
public _sector_floor_z
_sector_floor_z db 26 dup (?)
public _sector_lotag
_sector_lotag db 42958 dup (?)
public _window_bottom
_window_bottom db 4 dup (?)
public _window_top
_window_top db 4 dup (?)
public _window_right
_window_right db 4 dup (?)
public _window_left
_window_left db 14180 dup (?)
endif
end
