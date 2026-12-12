"""Experimental digital merchant fields from positioned table glyphs."""

import re
import unicodedata
from collections.abc import Sequence
from dataclasses import dataclass
from statistics import median

from ccparser.geometry import BBox, bbox_center_x, union_bbox
from ccparser.models import (
    DiscoveryColumnSummary,
    DiscoveryGlyphSummary,
    DiscoveryRowSummary,
    StatementResult,
    TableRegionSummary,
)


@dataclass(frozen=True, slots=True)
class MerchantField:
    text: str
    primary_box: BBox


def extract_merchant(
    columns: Sequence[DiscoveryColumnSummary], rows: Sequence[DiscoveryRowSummary]
) -> MerchantField | None:
    """Extract the printed merchant field of one transaction and its owned rows."""
    positions = [i for i, col in enumerate(columns) if col.role == "description"]
    if len(positions) != 1 or not rows:
        return None
    index = positions[0]
    if index == 0 or index + 1 == len(columns) or columns[index + 1].role != "date":
        return None
    trio = columns[index - 1 : index + 2]
    if not all(c.source_cells for c in trio):
        return None
    left, right, end = (c.source_cells[0].bbox[2] for c in trio)
    if not left < right < end or any(row.page_number != trio[1].page_number for row in rows):
        return None
    if any(
        not c.glyphs or any(g.source != "digital" for g in c.glyphs)
        for row in rows
        for c in row.cells
    ):
        return None
    # The transaction date anchors the primary baseline even if a tall
    # neighboring cell extends above it. Never promote a continuation.
    lines = _lines(rows[:1])
    anchors = [i for i, line in enumerate(lines) if _aligned(line, end)]
    if len(anchors) != 1:
        return None
    anchor = anchors[0]
    line = lines[anchor]
    if not (_aligned(line, left) or _aligned(line, right)):
        return None
    primary = _field(line, left, right)
    if not primary:
        return None
    box = union_bbox(g.bbox for g in primary)
    texts = [_render(primary)]
    size = median(g.size for g in primary)
    last = primary[0].origin[1]
    for line in [*lines[anchor + 1 :], *_lines(rows[1:])]:
        field = _field(line, left, right)
        if not field or not 0 < field[0].origin[1] - last <= size * 1.6:
            break
        # The next printed line can share a discovery row with a wider
        # explanation. Never resume after leaving the merchant field.
        if (
            len(field) != len(line)
            and min(abs(field[0].bbox[0] - box[0]), abs(field[-1].bbox[2] - box[2])) > size * 0.3
        ):
            break
        texts.append(_render(field))
        last = field[0].origin[1]
    return MerchantField(" ".join(texts), box)


def _aligned(line: Sequence[DiscoveryGlyphSummary], edge: float) -> bool:
    return any(abs(g.bbox[2] - edge) < g.size * 0.15 for g in line)


def _field(
    line: Sequence[DiscoveryGlyphSummary], left: float, right: float
) -> list[DiscoveryGlyphSummary]:
    field = [g for g in line if left < bbox_center_x(g.bbox) < right]
    if not field:
        return []
    start = line.index(field[0])
    stop = start + len(field)
    for i in (start, stop):
        if 0 < i < len(line) and line[i].bbox[0] - line[i - 1].bbox[2] < 0.12 * line[i].size:
            return []
    return field


def _lines(rows: Sequence[DiscoveryRowSummary]) -> list[list[DiscoveryGlyphSummary]]:
    glyphs = [g for r in rows for cell in r.cells for g in cell.glyphs if g.char.strip()]
    lines: list[list[DiscoveryGlyphSummary]] = []
    for glyph in sorted(glyphs, key=lambda g: g.origin[1]):
        if not lines or glyph.origin[1] - lines[-1][0].origin[1] > glyph.size * 0.25:
            lines.append([])
        lines[-1].append(glyph)
    for line in lines:
        line.sort(key=lambda g: g.bbox[0])
    return lines


def _render(line: Sequence[DiscoveryGlyphSummary]) -> str:
    physical = "".join(
        (" " if i and g.bbox[0] - line[i - 1].bbox[2] > g.size * 0.12 else "") + g.char
        for i, g in enumerate(line)
    )
    if not any(unicodedata.bidirectional(char) in {"R", "AL"} for char in physical):
        return physical
    # Traverse the RTL line from its leading edge, preserving the orientation
    # of embedded Latin identifiers and numbers.
    return re.sub(r"[A-Za-z0-9]+(?:[./_-][A-Za-z0-9]+)*", lambda m: m[0][::-1], physical[::-1])


def extract_merchants(statement: StatementResult) -> dict[str, MerchantField]:
    """Return supported merchant replacements by transaction ID for billed rows."""
    discovery = statement.discovery
    if discovery is None:
        return {}
    regions = tuple(region for group in discovery.groups for region in group.table_regions)
    lookup: dict[tuple[int, BBox], tuple[TableRegionSummary, DiscoveryRowSummary] | None] = {}
    for region in regions or discovery.table_regions:
        for row in region.rows:
            key = (row.page_number, row.bbox)
            lookup[key] = None if key in lookup else (region, row)

    fields: dict[str, MerchantField] = {}
    for index, primary in enumerate(statement.row_results):
        if primary.transaction is None:
            continue
        match = lookup.get((primary.page_number, primary.bbox))
        if match is None:
            continue
        region, start = match
        owned = [start]
        for tail in statement.row_results[index + 1 :]:
            if tail.transaction is not None or not any(
                d.startswith("merged_") for d in tail.diagnostics
            ):
                break
            attached = lookup.get((tail.page_number, tail.bbox))
            if attached is None or attached[0] is not region:
                owned.clear()
                break
            owned.append(attached[1])
        result = extract_merchant(region.table_schema.columns, owned)
        if result is not None:
            fields[primary.transaction.transaction_id] = result
    return fields
