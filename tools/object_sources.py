"""Validate symbolic source spans in the non-primary LE objects."""


def object_source_spans(registration):
    sizes = registration.get("other_object_sizes", {})
    if any(key not in ("2", "3") or type(size) is not int or size <= 0
           for key, size in sizes.items()):
        raise ValueError("Invalid additional object size")
    stored_sizes = registration.get("other_object_stored_sizes", {})
    if any(key not in sizes or type(size) is not int or not 0 < size <= sizes[key]
           for key, size in stored_sizes.items()):
        raise ValueError("Invalid stored object size")
    spans = registration.get("extra_object_sources", [])
    result = []
    extents = {}
    for span in spans:
        if "object_stored_size" in span or "object_relative_offset" in span:
            raise ValueError("Derived object context must not appear in source registrations")
        obj, offset, size = span["object"], span["offset"], span["size"]
        if type(obj) is not int or obj not in (2, 3) or str(obj) not in sizes:
            raise ValueError("Unsupported or unregistered source object")
        if type(offset) is not int or type(size) is not int or offset < 0 or size <= 0 or offset + size > stored_sizes.get(str(obj), sizes[str(obj)]):
            raise ValueError("Source span outside its LE object")
        extents.setdefault(obj, []).append((offset, size))
        if "terminal_implicit_high_zero" in span:
            if span["terminal_implicit_high_zero"] is not True or obj != 3 or "3" not in stored_sizes or offset + size != stored_sizes["3"]:
                raise ValueError("Implicit high zero requires the exact stored object-3 end")
            span = dict(span, object_stored_size=stored_sizes["3"])
        result.append(span)
    if 3 in extents:
        # The legacy fixture tuple stores a physical payload offset. Its
        # assembler binding is the address relative to object 3.
        offset = registration["bindings"]["ANG_TABLE"]
        size = registration["angle_table.asm"][1]
        if offset < 0 or size <= 0 or offset + size > stored_sizes.get("3", sizes["3"]):
            raise ValueError("Angle table outside its LE object")
        extents[3].append((offset, size))
    for rows in extents.values():
        end = 0
        for offset, size in sorted(rows):
            if offset < end:
                raise ValueError("Overlapping source spans in LE object")
            end = offset + size
    return result


def physical_object_span(span, registration, image):
    obj = span["object"]
    if obj not in (2, 3) or obj > len(image.objects) or image.objects[obj - 1][0] != registration["other_object_sizes"][str(obj)]:
        raise ValueError("Additional LE object size differs from registration")
    start = image.object_offset(obj)
    if str(obj) in registration.get("other_object_stored_sizes", {}):
        end = image.object_offset(obj + 1) if obj < len(image.objects) else len(image.payload)
        stored = min(image.objects[obj - 1][0], end - start)
        if stored != registration["other_object_stored_sizes"][str(obj)]:
            raise ValueError("Stored LE object size differs from registration")
    mapped = dict(span, offset=start + span["offset"], object_relative_offset=span["offset"])
    # Descriptor pages are object-relative in the source manifest.
    mapped["relocations"] = [row[:5] + [row[5] + start // 4096] if len(row) == 6 else list(row)
                             for row in span["relocations"]]
    return mapped
