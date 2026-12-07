"""Declared circular intervals; no assembly closure or biological inference."""


def segments(record, length):
    """Split an explicitly wrapped 1-based inclusive interval into native segments."""
    if type(length) is not int or length < 1:
        raise ValueError('contig length must be a positive integer')
    start, end = record['start'], record['end']
    wrap = record.get('wraps_origin', False)
    if type(wrap) is not bool or type(start) is not int or type(end) is not int:
        raise ValueError('integer endpoints and boolean wraps_origin required')
    if not (1 <= start <= length and 1 <= end <= length) or wrap != (start > end):
        raise ValueError('endpoint bounds/order disagree with explicit wraps_origin')
    return [(start, length), (1, end)] if wrap else [(start, end)]


def interval_length(record, length):
    return sum(end - start + 1 for start, end in segments(record, length))


def circular_geometry(a, b, length, window):
    """Minimum inter-feature gap, both increasing/decreasing-coordinate arcs and ties."""
    aa, bb = segments(a, length), segments(b, length)
    overlap = sum(max(0, min(a2, b2) - max(a1, b1) + 1)
                  for a1, a2 in aa for b1, b2 in bb)
    clockwise = counterclockwise = None
    side = 'overlap'
    relative = 'unresolved'
    if overlap:
        gap, direction = 0, 'overlap'
    else:
        clockwise = (b['start'] - a['end'] - 1) % length
        counterclockwise = (a['start'] - b['end'] - 1) % length
        gap = min(clockwise, counterclockwise)
        direction = ('equal_arcs' if clockwise == counterclockwise else
                     'clockwise' if clockwise < counterclockwise else 'counterclockwise')
        side = direction
        if direction == 'equal_arcs':
            relative = 'ambiguous_equal_arcs'
        elif a['strand'] in ('+', '-'):
            upstream = (direction == 'counterclockwise') == (a['strand'] == '+')
            relative = 'upstream_by_coordinates' if upstream else 'downstream_by_coordinates'
    orientation = ('unknown' if 'unknown' in (a['strand'], b['strand']) else
                   'same_strand' if a['strand'] == b['strand'] else 'opposite_strand')
    result = dict(relationship='overlap' if overlap else 'adjacent' if gap == 0 else 'separated',
                  overlap_bp=overlap, gap_bp=gap, mobile_genomic_side=side,
                  relative_position=relative, orientation=orientation,
                  resistance_contains_mobile=overlap == interval_length(b, length),
                  mobile_contains_resistance=overlap == interval_length(a, length),
                  contig_topology='circular', clockwise_gap_bp=clockwise,
                  counterclockwise_gap_bp=counterclockwise, shortest_arc_direction=direction,
                  direction_ambiguous=direction == 'equal_arcs',
                  distance_convention='minimum_inter_feature_gap_on_circle',
                  resistance_wraps_origin=a.get('wraps_origin', False),
                  mobile_wraps_origin=b.get('wraps_origin', False))
    # A declared closed circle has no assembly-end clearance/truncation.
    for prefix in ('resistance', 'mobile'):
        for side in ('left', 'right'):
            result[prefix + '_' + side + '_clearance'] = None
    return result


def display_fragments(record, anchor_start, length, flank):
    """Lift intervals into one anchor-centred window without repeating any base."""
    span = interval_length(record, length)
    if 2 * flank + 1 > length:
        raise ValueError('circular comparison window exceeds one revolution; reduce --flank')
    # Canonical starts are nearest signed offsets; an exact antipodal start uses +L/2.
    start = (record['start'] - anchor_start) % length
    if start > length / 2:
        start -= length
    end = start + span - 1
    fragments = []
    # A feature occupies at most one complete revolution; +/- one lift is sufficient.
    for shift in (-length, 0, length):
        a, b = start + shift, end + shift
        if a <= flank and b >= -flank:
            fragments.append(dict(offset_start=a, offset_end=b,
                                  display_start=max(a, -flank), display_end=min(b, flank),
                                  clipped_left=a < -flank, clipped_right=b > flank))
    fragments.sort(key=lambda row: row['display_start'])
    return start, end, fragments
