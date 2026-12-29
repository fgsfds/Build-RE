/* Indexed by the status returned from the handle store. */
char *mc_tree_error_strings[] = {
    "No error",
    "Key not found or duplicate",
    "Null tree or past first/last entry",
    "Memory allocation failure",
    "Tree capacity failure (too many keys)",
    "Node allocation error or invalid node file",
    "Page allocation error or invalid page file",
    "File open/close failure!",
    "File seek failure!",
    "File read/write failure!",
    "<unknown error>",
};
