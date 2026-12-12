"""Invented digital rows for the merchant glyph profile."""

from ccparser.models import (
    DiscoveryCellSummary,
    DiscoveryColumnSummary,
    DiscoveryGlyphSummary,
    DiscoveryRowSummary,
)
from experiments.row_extraction.merchant_glyphs import extract_merchant


def _cell(text: str, x: float, y: float = 50) -> DiscoveryCellSummary:
    glyphs = tuple(
        DiscoveryGlyphSummary(
            char=char,
            bbox=(x + i * 4, y - 8, x + i * 4 + 4, y + 2),
            origin=(x + i * 4, y),
            font="Synthetic",
            size=10,
            source="digital",
            confidence=1,
        )
        for i, char in enumerate(text)
    )
    return DiscoveryCellSummary(
        page_number=1,
        bbox=(x, y - 8, x + 4 * len(text), y + 2),
        text=text,
        glyphs=glyphs,
        confidence=1,
    )


def _row(*cells: DiscoveryCellSummary) -> DiscoveryRowSummary:
    return DiscoveryRowSummary(
        page_number=1,
        bbox=(
            min(c.bbox[0] for c in cells),
            min(c.bbox[1] for c in cells),
            max(c.bbox[2] for c in cells),
            max(c.bbox[3] for c in cells),
        ),
        cells=cells,
        confidence=1,
    )


def _columns() -> tuple[DiscoveryColumnSummary, ...]:
    # Right-aligned headings end at 40, 140 and 200. Midpoints cut the
    # merchant field on the left and admit an indicator on the right.
    return tuple(
        DiscoveryColumnSummary(
            index=i,
            page_number=1,
            bbox=(left, 10, right, 200),
            relative_x0=left / 200,
            relative_x1=right / 200,
            role=role,
            source_cells=(_cell(label, x, 20),),
            confidence=1,
        )
        for i, (role, label, x, left, right) in enumerate(
            (
                ("original_amount", "Amount", 16, 0, 76),
                ("description", "Merchant", 108, 76, 158),
                ("date", "Date", 184, 158, 200),
            )
        )
    )


def test_separates_indicator_without_losing_field_across_midpoint() -> None:
    row = _row(
        _cell("7.00", 24),
        _cell("BLUE", 48),
        _cell("MARKET", 68),
        _cell("Q", 146),
        _cell("04/05/2026", 160),
    )
    result = extract_merchant(_columns(), [row])
    assert result is not None
    assert result.text == "BLUE MARKET"
    assert result.primary_box == (48, 42, 92, 52)


def test_preserves_native_rtl_punctuation_and_inside_field_code() -> None:
    row = _row(_cell("8.00", 24), _cell('27 בא-"ןג', 104), _cell("01/01/2026", 160))
    result = extract_merchant(_columns(), [row])
    assert result is not None
    assert result.text == 'גן"-אב 27'


def test_preserves_gap_around_standalone_hyphen() -> None:
    row = _row(_cell("8.00", 24), _cell("םי - רה", 112), _cell("01/01/2026", 160))
    result = extract_merchant(_columns(), [row])
    assert result is not None
    assert result.text == "הר - ים"


def test_keeps_merchant_line_before_wide_detail_in_one_attached_row() -> None:
    first = _row(_cell("7.00", 24), _cell("STORE", 48), _cell("K", 146), _cell("04/05/2026", 160))
    detail = _row(
        _cell("4739", 48, 61), _cell("conversion fee detail", 28, 72), _cell("note", 48, 83)
    )
    result = extract_merchant(_columns(), [first, detail])
    assert result is not None
    assert result.text == "STORE 4739"
    assert result.primary_box == (48, 42, 68, 52)


def test_keeps_aligned_wrapped_text_beside_a_separate_column() -> None:
    first = _row(_cell("7.00", 24), _cell("STORE", 120), _cell("04/05/2026", 160))
    wrap = _row(_cell("Other", 20, 61), _cell("ROAD", 124, 61))
    result = extract_merchant(_columns(), [first, wrap])
    assert result is not None
    assert result.text == "STORE ROAD"


def test_rejects_an_unproven_right_aligned_profile() -> None:
    row = _row(_cell("7.00", 12), _cell("Bakery", 80), _cell("04/05/2026", 150))
    assert extract_merchant(_columns(), [row]) is None


def test_header_edge_must_not_split_a_contiguous_token() -> None:
    row = _row(_cell("7.00", 24), _cell("MARKET", 124), _cell("04/05/2026", 160))
    assert extract_merchant(_columns(), [row]) is None


def test_does_not_join_a_field_from_another_page() -> None:
    row = _row(_cell("7.00", 24), _cell("KIOSK", 120), _cell("04/05/2026", 160))
    other = _row(_cell("ALT", 128, 61)).model_copy(update={"page_number": 2})
    assert extract_merchant(_columns(), [row, other]) is None


def test_ignores_detached_and_full_width_details() -> None:
    first = _row(_cell("7.00", 24), _cell("STORE", 48), _cell("K", 146), _cell("04/05/2026", 160))
    for tail in [
        _row(_cell("explanation", 48, 90)),
        _row(_cell("full width detail", 8, 62), _cell("line", 144, 62)),
    ]:
        result = extract_merchant(_columns(), [first, tail])
        assert result is not None
        assert result.text == "STORE"


def test_statement_profile_uses_only_explicitly_attached_rows() -> None:
    from decimal import Decimal

    from ccparser.models import (
        DiscoveryTableSchemaSummary,
        RowNormalizationSummary,
        StatementDiscoverySummary,
        StatementResult,
        Status,
        TableRegionSummary,
        Transaction,
        TransactionKind,
    )
    from experiments.row_extraction.merchant_glyphs import extract_merchants

    primary = _row(_cell("7.00", 24), _cell("LAKE", 48), _cell("Q", 146), _cell("04/05/2026", 160))
    tail = _row(_cell("SIDE", 48, 61))
    rows = (primary, tail)
    columns = _columns()
    header = _row(*(c.source_cells[0] for c in columns))
    schema = DiscoveryTableSchemaSummary(
        page_number=1,
        bbox=(0, 10, 200, 70),
        columns=columns,
        header_cells=header.cells,
        sample_cells=primary.cells,
        confidence=1,
    )
    region = TableRegionSummary(
        page_number=1,
        bbox=schema.bbox,
        header_evidence=(),
        column_roles=tuple(c.role for c in columns),
        row_count=2,
        header=header,
        rows=rows,
        table_schema=schema,
        confidence=1,
    )
    discovery = StatementDiscoverySummary(
        classification="statement", table_regions=(region,), confidence=1
    )
    transaction = Transaction(
        transaction_id="a",
        kind=TransactionKind.CHARGE,
        billed_amount=Decimal("7"),
        billing_currency="USD",
        reconciliation_group_ids=("g",),
    )
    first = RowNormalizationSummary(
        page_number=1,
        bbox=primary.bbox,
        raw_text="primary",
        evidence=(),
        transaction=transaction,
        confidence=1,
    )
    for attached, expected in [(True, "LAKE SIDE"), (False, "LAKE")]:
        second = RowNormalizationSummary(
            page_number=1,
            bbox=tail.bbox,
            raw_text="tail",
            evidence=(),
            confidence=1,
            diagnostics=("merged_description_continuation",) if attached else (),
        )
        statement = StatementResult(
            groups=(),
            status=Status.UNRECONCILED,
            transactions=(transaction,),
            row_results=(first, second),
            discovery=discovery,
        )
        assert extract_merchants(statement)["a"].text == expected
        assert transaction.merchant is None


def test_primary_box_ignores_tall_neighbor_outside_field_and_date() -> None:
    row = _row(
        _cell("Note", 2, 44),
        _cell("7.00", 24),
        _cell("MARKET", 116),
        _cell("04/05/2026", 160),
        _cell("Tail", 10, 56),
    )
    result = extract_merchant(_columns(), [row])
    assert result is not None
    assert result.text == "MARKET"
    assert result.primary_box == (116, 42, 140, 52)


def test_does_not_promote_a_continuation_when_primary_is_blank() -> None:
    row = _row(_cell("7.00", 24), _cell("04/05/2026", 160))
    tail = _row(_cell("CHARGE", 116, 61))
    assert extract_merchant(_columns(), [row, tail]) is None


def test_does_not_replace_a_partially_positioned_field() -> None:
    unlocated = _cell("GAP", 72).model_copy(update={"glyphs": ()})
    row = _row(_cell("7.00", 24), _cell("FIELD", 48), unlocated, _cell("04/05/2026", 160))
    assert extract_merchant(_columns(), [row]) is None


def test_rejects_multiple_date_anchors_in_a_single_primary_row() -> None:
    row = _row(
        _cell("7.00", 24),
        _cell("FIRST", 48),
        _cell("04/05/2026", 160),
        _cell("SECOND", 48, 61),
        _cell("05/05/2026", 160, 61),
    )
    assert extract_merchant(_columns(), [row]) is None


def test_preserves_multiple_owned_lines_and_repeated_code() -> None:
    primary = _row(_cell("7.00", 24), _cell("A-2", 48), _cell("04/05/2026", 160))
    rows = [primary, _row(_cell("A-2", 48, 61)), _row(_cell("SHOP.EXAMPLE", 48, 72))]
    result = extract_merchant(_columns(), rows)
    assert result is not None
    assert result.text == "A-2 A-2 SHOP.EXAMPLE"
