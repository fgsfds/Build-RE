; Sparse uninitialized storage for menu and display trials. Match the
; demo data offsets so pointers passed between world rendering
; and menu calls stay comparable. Each BSS contribution starts on
; an aligned boundary and keeps all local public offsets below 64 KiB.
.386
.model flat
.data?

ifdef VD00
    db 1392 dup (?)
public _listener_view_format
_listener_view_format db 20 dup (?)
public _frame_out_of_sync_text
_frame_out_of_sync_text db 13 dup (?)
public _frame_missed_packet_text
_frame_missed_packet_text db 1886 dup (?)
public _menu_on_caption
_menu_on_caption db 4 dup (?)
public _menu_off_caption
_menu_off_caption db 4653 dup (?)
public _character_types
_character_types db 837 dup (?)
public _toggled_mode
_toggled_mode label byte
public _gameplay_hud_status_mode
_gameplay_hud_status_mode db 2431 dup (?)
public _weapon_tile
_weapon_tile db 2 dup (?)
public _close_hit_tile
_close_hit_tile db 4095 dup (?)
public _cursor_mode
_cursor_mode label byte
public _gameplay_hud_cursor_mode
_gameplay_hud_cursor_mode db 3 dup (?)
public _world_tilt
_world_tilt db 176 dup (?)
public _network_enabled
_network_enabled db 66 dup (?)
public _frame_sync_error
_frame_sync_error db 14 dup (?)
public _frame_view_scale_shift
_frame_view_scale_shift label byte
public _detailmode
_detailmode label byte
public _world_scale_shift
_world_scale_shift db 18 dup (?)
public _listener_index
_listener_index label byte
public _screenpeek
_screenpeek db 61222 dup (?)
endif

ifdef VD01
    db 14 dup (?)
public _close_hit_last_tick
_close_hit_last_tick db 4 dup (?)
public _close_hit_frame
_close_hit_frame db 426 dup (?)
public _menu_first_row_y
_menu_first_row_y db 8 dup (?)
public _menu_color_frame
_menu_color_frame db 4 dup (?)
public _menu_font_zoom
_menu_font_zoom db 12 dup (?)
public _small_text_character_widths
_small_text_character_widths db 12 dup (?)
public _menu_row_height
_menu_row_height db 12 dup (?)
public _menu_plain_row_height
_menu_plain_row_height db 834 dup (?)
public _editing_save_slot_name
_editing_save_slot_name db 1 dup (?)
public _menu_redraw_pending
_menu_redraw_pending db 1282 dup (?)
public _gameplay_hud_key
_gameplay_hud_key db 1391 dup (?)
public _cachecount
_cachecount label byte
public _gameplay_hud_cachecount
_gameplay_hud_cachecount db 284 dup (?)
public _frame_missed_packet
_frame_missed_packet db 4 dup (?)
public _numplayers
_numplayers label byte
public _gameplay_viewport_players
_gameplay_viewport_players label byte
public _player_count
_player_count db 2 dup (?)
public _local_player
_local_player label byte
public _myconnectindex
_myconnectindex db 41610 dup (?)
public _status_message_buffer
_status_message_buffer db 10896 dup (?)
public _oang
_oang label byte
public _previous_angle
_previous_angle db 49188 dup (?)
endif

ifdef VD02
    db 12 dup (?)
public _ohoriz
_ohoriz label byte
public _previous_horizon
_previous_horizon db 64 dup (?)
public _previous_z
_previous_z label byte
public _oposz
_oposz db 64 dup (?)
public _oposx
_oposx label byte
public _previous_x
_previous_x db 64 dup (?)
public _oposy
_oposy label byte
public _previous_y
_previous_y db 64 dup (?)
public _ozoom
_ozoom label byte
public _previous_zoom
_previous_zoom db 188756 dup (?)
endif

ifdef VD03
    db 12 dup (?)
public _weapon_input
_weapon_input db 112 dup (?)
public _render_view_sector
_render_view_sector label byte
public _cursectnum
_cursectnum label byte
public _player_sector
_player_sector db 32 dup (?)
public _player_z
_player_z label byte
public _posz
_posz label byte
public _render_view_z
_render_view_z db 64 dup (?)
public _player_y
_player_y label byte
public _posy
_posy label byte
public _render_view_y
_render_view_y db 64 dup (?)
public _render_view_x
_render_view_x label byte
public _player_x
_player_x label byte
public _posx
_posx db 128 dup (?)
public _player_zoom
_player_zoom label byte
public _zoom
_zoom db 33024 dup (?)
public _player_mode
_player_mode label byte
public _dimensionmode
_dimensionmode db 112 dup (?)
public _render_view_horizon
_render_view_horizon label byte
public _player_horizon
_player_horizon label byte
public _horiz
_horiz db 192 dup (?)
public _overlay_enabled
_overlay_enabled db 64 dup (?)
public _render_view_angle
_render_view_angle label byte
public _player_angle
_player_angle label byte
public _ang
_ang db 272 dup (?)
public _status_right_tenths
_status_right_tenths db 64 dup (?)
public _overlay_column_top
_overlay_column_top label byte
public _overlay_column_delta
_overlay_column_delta db 17744 dup (?)
public _frame2draw
_frame2draw label byte
public _player_in_split_view
_player_in_split_view db 400 dup (?)
public _frameskipcnt
_frameskipcnt label byte
public _viewport_age
_viewport_age db 128 dup (?)
public _gameplay_hud_keys
_gameplay_hud_keys label byte
public _key_state
_key_state db 63 dup (?)
public _frame_view_scale_key
_frame_view_scale_key db 1217 dup (?)
public _gameplay_hud_error_buffer
_gameplay_hud_error_buffer label byte
public _error_buffer
_error_buffer db 62036 dup (?)
endif

ifdef VD04
    db 12 dup (?)
public _timed_message_deadline
_timed_message_deadline db 32 dup (?)
public _smoothratio
_smoothratio db 76 dup (?)
public _frame_text_message_timeout
_frame_text_message_timeout db 14696 dup (?)
public _timed_message_source
_timed_message_source db 13416 dup (?)
public _overhead_map_width
_overhead_map_width db 16 dup (?)
public _weapon_x_offset
_weapon_x_offset db 2 dup (?)
public _weapon_y_offset
_weapon_y_offset db 6538 dup (?)
public _timed_message_length
_timed_message_length db 1001324 dup (?)
endif

ifdef VD05
    db 8 dup (?)
public _confirm_entries
_confirm_entries db 40 dup (?)
public _options_entries
_options_entries db 24 dup (?)
public _pause_entries
_pause_entries db 168 dup (?)
public _controller_entries
_controller_entries db 272 dup (?)
public _key_confirm_entries
_key_confirm_entries db 892 dup (?)
public _demo_entries
_demo_entries db 16 dup (?)
public _help_entries
_help_entries db 20 dup (?)
public _help_extra_entries
_help_extra_entries db 48 dup (?)
public _mouse_button_entries
_mouse_button_entries db 12 dup (?)
public _mouse_entries
_mouse_entries db 20 dup (?)
public _difficulty_entries
_difficulty_entries db 24 dup (?)
public _audio_entries
_audio_entries db 32 dup (?)
public _limits_entries
_limits_entries db 112488 dup (?)
endif

ifdef VD06
    db 8 dup (?)
public _next_player
_next_player label byte
public _connectpoint2
_connectpoint2 db 1298 dup (?)
public _connecthead
_connecthead label byte
public _first_player
_first_player db 373782 dup (?)
endif

ifdef VD07
public _sector_visibility_window
_sector_visibility_window db 4096 dup (?)
public _show2dsector
_show2dsector db 1792 dup (?)
public _gotpic
_gotpic db 17920 dup (?)
public _startumost
_startumost db 3200 dup (?)
public _tilesizx
_tilesizx db 204 dup (?)
public _overlay_width
_overlay_width db 7988 dup (?)
public _tilesizy
_tilesizy db 204 dup (?)
public _overlay_height
_overlay_height db 16180 dup (?)
public _startdmost
_startdmost db 3200 dup (?)
public _walock
_walock db 4094 dup (?)
public _offscreen_tile_lock
_offscreen_tile_lock db 24578 dup (?)
endif

ifdef VD08
public _waloff
_waloff db 16376 dup (?)
public _offscreen_tile_handle
_offscreen_tile_handle db 493320 dup (?)
endif

ifdef VD09
public _sector
_sector label byte
public _weapon_sectors
_weapon_sectors label byte
public _world_sectors
_world_sectors db 42992 dup (?)
public _window_bottom
_window_bottom label byte
public _gameplay_hud_window_bottom
_gameplay_hud_window_bottom label byte
public _windowy2
_windowy2 label byte
public _close_hit_bottom
_close_hit_bottom db 4 dup (?)
public _close_hit_top
_close_hit_top label byte
public _windowy1
_windowy1 label byte
public _gameplay_hud_window_top
_gameplay_hud_window_top label byte
public _window_top
_window_top db 4 dup (?)
public _window_right
_window_right label byte
public _windowx2
_windowx2 label byte
public _gameplay_hud_window_right
_gameplay_hud_window_right label byte
public _close_hit_right
_close_hit_right db 4 dup (?)
public _windowx1
_windowx1 label byte
public _gameplay_hud_window_left
_gameplay_hud_window_left label byte
public _window_left
_window_left label byte
public _close_hit_left
_close_hit_left db 12 dup (?)
public _intro_visibility
_intro_visibility db 4820 dup (?)
public _viewingrange
_viewingrange db 12 dup (?)
public _frame_totalclock
_frame_totalclock label byte
public _totalclock
_totalclock label byte
public _close_hit_totalclock
_close_hit_totalclock db 4 dup (?)
public _presentation_height
_presentation_height label byte
public _gameplay_viewport_height
_gameplay_viewport_height label byte
public _ydim
_ydim db 4 dup (?)
public _gameplay_viewport_width
_gameplay_viewport_width label byte
public _presentation_width
_presentation_width label byte
public _xdim
_xdim db 4939 dup (?)
public _video_backend
_video_backend db 4389 dup (?)
endif
end
