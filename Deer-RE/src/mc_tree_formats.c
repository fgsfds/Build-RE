/* Probe for a free .BTR name, then return its path without the extension. */
char mc_default_directory[] = ".";
char mc_tree_extension[] = ".BTR";
char mc_tree_probe_format[] = "%s\\MC$%05u%s";
char mc_tree_name_format[] = "%s\\MC$%05u";
static char align_after_formats[3] = {0};
