"""Validate symbolic source spans in the non-primary LE objects."""


def object_source_spans(registration):
    sizes = registration.get("other_object_sizes", {})
    if any(key not in ("2", "3") or type(size) is not int or size <= 0
           for key, size in sizes.items()):
        raise ValueError("Invalid additional object size")
    spans = registration.get("extra_object_sources", [])
    extents = {}
    for span in spans:
        obj, offset, size = span["object"], span["offset"], span["size"]
        if type(obj) is not int or obj not in (2, 3) or str(obj) not in sizes:
            raise ValueError("Unsupported or unregistered source object")
        if type(offset) is not int or type(size) is not int or offset < 0 or size <= 0 or offset + size > sizes[str(obj)]:
            raise ValueError("Source span outside its LE object")
        extents.setdefault(obj, []).append((offset, size))
    if 3 in extents:
        offset, size, _ = registration["angle_table.asm"]
        if offset < 0 or size <= 0 or offset + size > sizes["3"]:
            raise ValueError("Angle table outside its LE object")
        extents[3].append((offset, size))
    for rows in extents.values():
        end = 0
        for offset, size in sorted(rows):
            if offset < end:
                raise ValueError("Overlapping source spans in LE object")
            end = offset + size
    return spans


def physical_object_span(span, registration, image):
    obj = span["object"]
    if obj not in (2, 3) or obj > len(image.objects) or image.objects[obj - 1][0] != registration["other_object_sizes"][str(obj)]:
        raise ValueError("Additional LE object size differs from registration")
    return dict(span, offset=image.object_offset(obj) + span["offset"])
