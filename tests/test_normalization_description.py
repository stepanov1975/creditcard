from __future__ import annotations

import pytest

import ccparser.normalization_description as normalization_description
from ccparser.date_tokens import DateTokenStyle
from ccparser.discovery import DiscoveredDateYearContext
from ccparser.evidence import Word
from ccparser.layout import (
    Cell,
    ColumnRole,
    ColumnSpec,
    Row,
    TableRegion,
    TableSchema,
    infer_column_roles,
)
from ccparser.models import EvidenceReference
from ccparser.normalization_description import (
    _render_selected_description,
    derive_merchant,
    extract_description,
    is_description_continuation,
)
from ccparser.semantic_evidence import (
    DescriptionExtraction,
    EvidenceClaim,
    EvidenceLedger,
    SemanticOwner,
)


def test_normalization_description_exports_exact_public_contract() -> None:
    assert normalization_description.__all__ == [
        "extract_description",
        "has_processor_reference_alignment",
        "is_description_continuation",
        "is_numeric_processor_reference",
        "is_standalone_primary_description",
        "matching_positioned_cell_text",
    ]


def test_description_extractor_is_real_public_definition() -> None:
    assert extract_description.__name__ == "extract_description"


def _word(text: str, x0: float, x1: float, y: float = 30.0) -> Word:
    return Word(
        text=text,
        bbox=(x0, y, x1, y + 10.0),
        source="digital",
        confidence=1.0,
    )


def _cell(
    text: str,
    column: int,
    y: float = 30.0,
    *,
    bbox: tuple[float, float, float, float] | None = None,
    words: tuple[Word, ...] = (),
) -> Cell:
    x0 = column * 50.0
    return Cell(
        page_number=1,
        bbox=bbox or (x0, y, x0 + 40.0, y + 10.0),
        text=text,
        words=words,
        confidence=1.0,
    )


def _row(*cells: Cell, diagnostics: tuple[str, ...] = ()) -> Row:
    return Row(
        page_number=1,
        bbox=(
            min(cell.bbox[0] for cell in cells),
            min(cell.bbox[1] for cell in cells),
            max(cell.bbox[2] for cell in cells),
            max(cell.bbox[3] for cell in cells),
        ),
        cells=cells,
        confidence=1.0,
        diagnostics=diagnostics,
    )


def _region(
    roles: tuple[ColumnRole, ...],
    rows: tuple[Row, ...],
    *,
    headers: tuple[str, ...] | None = None,
) -> TableRegion:
    header_texts = headers or tuple(role.value for role in roles)
    header_cells = tuple(_cell(text, index, 10.0) for index, text in enumerate(header_texts))
    columns = tuple(
        ColumnSpec(
            index=index,
            page_number=1,
            bbox=(index * 50.0, 10.0, index * 50.0 + 40.0, 200.0),
            relative_x0=index / len(roles),
            relative_x1=(index + 1) / len(roles),
            role=role,
            source_cells=(header_cells[index],),
            confidence=1.0,
        )
        for index, role in enumerate(roles)
    )
    header = _row(*header_cells)
    return TableRegion(
        page_number=1,
        bbox=(0.0, 10.0, len(roles) * 50.0 - 10.0, max(row.bbox[3] for row in rows)),
        header=header,
        rows=rows,
        table_schema=TableSchema(
            page_number=1,
            bbox=(0.0, 10.0, len(roles) * 50.0 - 10.0, 200.0),
            columns=columns,
            header_cells=header_cells,
            sample_cells=tuple(cell for row in rows for cell in row.cells),
            confidence=1.0,
        ),
        confidence=1.0,
    )


def _year_context() -> DiscoveredDateYearContext:
    return DiscoveredDateYearContext(
        year=2026,
        style=DateTokenStyle.DAY_FIRST_SLASH,
        evidence=(
            EvidenceReference(
                page_number=1,
                bbox=(0.0, 0.0, 40.0, 10.0),
                raw_text="statement date 2026",
            ),
        ),
        confidence=1.0,
    )


def _claim(
    owner: SemanticOwner,
    ledger: EvidenceLedger,
    *cells: Cell,
) -> EvidenceClaim:
    return EvidenceClaim(
        owner,
        frozenset(atom_id for cell in cells for atom_id in ledger.atoms_for_cell(cell)),
    )


def _description_band_with_extra_cell(
    extra: Cell,
    *,
    primary_text: str = "Merchant",
) -> tuple[Row, TableRegion, Cell]:
    return _description_band_with_extra_cells((extra,), primary_text=primary_text)


def _description_band_with_extra_cells(
    extras: tuple[Cell, ...],
    *,
    primary_text: str = "Merchant",
) -> tuple[Row, TableRegion, Cell]:
    merchant = _cell(
        primary_text,
        1,
        bbox=(50.0, 30.0, 90.0, 40.0),
        words=(_word(primary_text, 50.0, 90.0),),
    )
    row = _row(
        _cell("01/02/2026", 0, bbox=(0.0, 30.0, 40.0, 40.0)),
        merchant,
        *extras,
        _cell("10.00", 3, bbox=(160.0, 30.0, 200.0, 40.0)),
    )
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (row,),
    )
    columns = (
        region.table_schema.columns[0].model_copy(update={"bbox": (0.0, 10.0, 44.0, 200.0)}),
        region.table_schema.columns[1].model_copy(update={"bbox": (45.0, 10.0, 145.0, 200.0)}),
        region.table_schema.columns[2].model_copy(update={"bbox": (146.0, 10.0, 200.0, 200.0)}),
    )
    return (
        row,
        region.model_copy(
            update={"table_schema": region.table_schema.model_copy(update={"columns": columns})}
        ),
        merchant,
    )


def test_description_extracts_ordinary_text_with_exact_claim() -> None:
    description = _cell("Ordinary Merchant", 1)
    row = _row(_cell("24/06/2026", 0), description, _cell("10.00", 2))
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (row,),
    )
    ledger = EvidenceLedger.from_rows((row,))

    assert extract_description((row,), region, None, ledger) == DescriptionExtraction(
        "Ordinary Merchant",
        (_claim(SemanticOwner.DESCRIPTION, ledger, description),),
        (),
    )


def test_description_uses_complete_digital_cell_text_when_atom_rendering_disagrees(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    words = (
        _word("SERVICE", 50.0, 75.0),
        _word("REGION", 77.0, 100.0),
        _word("ל", 125.0, 130.0),
    )
    cell = _cell(
        "SERVICE REGION ל",
        1,
        bbox=(50.0, 30.0, 130.0, 40.0),
        words=words,
    )
    row = _row(cell)
    ledger = EvidenceLedger.from_rows((row,))
    atom_ids = ledger.atoms_for_cell(cell)
    monkeypatch.setattr(EvidenceLedger, "render", lambda self, selected: "REGION SERVICEREGION ל")

    assert _render_selected_description(ledger, cell, atom_ids) == "SERVICE REGION ל"
    assert _render_selected_description(ledger, cell, frozenset((min(atom_ids),))) == (
        "REGION SERVICEREGION ל"
    )


@pytest.mark.parametrize(
    ("description", "expected", "diagnostics"),
    (
        ("Merchant ל IRELAND", "Merchant ל IRELAND", ()),
        (" Merchant  123456 ", "Merchant 123456", ()),
        (None, None, ()),
        (" ", None, ("missing_merchant",)),
    ),
)
def test_merchant_publishes_complete_field(
    description: str | None, expected: str | None, diagnostics: tuple[str, ...]
) -> None:
    assert derive_merchant(description=description) == (expected, diagnostics)


def test_description_preserves_reference_text_inside_merchant_field() -> None:
    reference_text = "123-456"
    reference = _cell(
        reference_text,
        2,
        bbox=(105.0, 30.0, 128.0, 40.0),
        words=(
            Word(
                text=reference_text,
                bbox=(105.0, 30.0, 128.0, 40.0),
                source="ocr",
                confidence=0.97,
            ),
        ),
    )
    row, region, merchant = _description_band_with_extra_cell(reference)
    ledger = EvidenceLedger.from_rows((row,))

    assert extract_description((row,), region, None, ledger) == DescriptionExtraction(
        "Merchant 123-456",
        (_claim(SemanticOwner.DESCRIPTION, ledger, merchant, reference),),
        (),
    )


def test_description_preserves_small_reference_text_in_field() -> None:
    reference_text = "123-456"
    reference = _cell(
        reference_text,
        2,
        bbox=(105.0, 34.5, 128.0, 35.5),
        words=(
            Word(
                text=reference_text,
                bbox=(105.0, 34.5, 128.0, 35.5),
                source="ocr",
                confidence=0.97,
            ),
        ),
    )
    row, region, _ = _description_band_with_extra_cell(reference)
    ledger = EvidenceLedger.from_rows((row,))

    extraction = extract_description((row,), region, None, ledger)

    assert all(claim.owner is not SemanticOwner.PROCESSOR_REFERENCE for claim in extraction.claims)
    assert (
        not ledger.atoms_for_cell(reference)
        & ledger.validate_claims(extraction.claims).unclaimed_atom_ids
    )


@pytest.mark.parametrize(
    "words",
    (
        (),
        (
            Word(
                text="765-432",
                bbox=(105.0, 30.0, 128.0, 40.0),
                source="ocr",
                confidence=0.97,
            ),
        ),
    ),
    ids=("cell-text-only", "mismatched-word"),
)
def test_description_preserves_fallback_reference_text_beside_positioned_merchant(
    words: tuple[Word, ...],
) -> None:
    reference = _cell(
        "123-456",
        2,
        bbox=(105.0, 30.0, 128.0, 40.0),
        words=words,
    )
    row, region, merchant = _description_band_with_extra_cell(reference)
    ledger = EvidenceLedger.from_rows((row,))

    extraction = extract_description((row,), region, None, ledger)

    assert extraction == DescriptionExtraction(
        "Merchant 123-456",
        (_claim(SemanticOwner.DESCRIPTION, ledger, merchant, reference),),
        (),
    )
    assert all(claim.owner is not SemanticOwner.PROCESSOR_REFERENCE for claim in extraction.claims)


def test_description_preserves_numeric_cell_without_corroboration() -> None:
    numeric = _cell(
        "123456",
        2,
        bbox=(105.0, 30.0, 128.0, 40.0),
        words=(_word("123456", 105.0, 128.0),),
    )
    row, region, merchant = _description_band_with_extra_cell(numeric)
    ledger = EvidenceLedger.from_rows((row,))

    extraction = extract_description((row,), region, None, ledger)
    validation = ledger.validate_claims(extraction.claims)

    assert extraction == DescriptionExtraction(
        "Merchant 123456",
        (_claim(SemanticOwner.DESCRIPTION, ledger, merchant, numeric),),
        (),
    )
    assert not ledger.atoms_for_cell(numeric) & validation.unclaimed_atom_ids


def test_description_preserves_reference_beside_numeric_primary_cell() -> None:
    reference = _cell(
        "123-456",
        2,
        bbox=(105.0, 30.0, 128.0, 40.0),
        words=(_word("123-456", 105.0, 128.0),),
    )
    row, region, primary = _description_band_with_extra_cell(
        reference,
        primary_text="12",
    )
    ledger = EvidenceLedger.from_rows((row,))

    assert extract_description((row,), region, None, ledger) == DescriptionExtraction(
        "12 123-456",
        (_claim(SemanticOwner.DESCRIPTION, ledger, primary, reference),),
        (),
    )


def test_description_preserves_processor_shaped_cluster_with_competing_numeric_text() -> None:
    description = _cell(
        "Merchant 42 123-456",
        1,
        bbox=(50.0, 30.0, 99.0, 40.0),
        words=(
            _word("Merchant", 50.0, 68.0),
            _word("42", 70.0, 76.0),
            _word("123-456", 90.0, 99.0),
        ),
    )
    row = _row(_cell("01/02/2026", 0), description, _cell("10.00", 2))
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (row,),
    )
    ledger = EvidenceLedger.from_rows((row,))

    assert extract_description((row,), region, None, ledger) == DescriptionExtraction(
        "Merchant 42 123-456",
        (_claim(SemanticOwner.DESCRIPTION, ledger, description),),
        (),
    )


def test_description_does_not_claim_dashed_cluster_beside_typed_currency_primary() -> None:
    description = _cell(
        "USD 123-456",
        1,
        bbox=(50.0, 30.0, 99.0, 40.0),
        words=(
            _word("USD", 50.0, 68.0),
            _word("123-456", 78.0, 99.0),
        ),
    )
    row = _row(_cell("01/02/2026", 0), description, _cell("10.00", 2))
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (row,),
    )
    ledger = EvidenceLedger.from_rows((row,))

    extraction = extract_description((row,), region, None, ledger)

    assert extraction.value == "USD 123-456"
    assert all(claim.owner is not SemanticOwner.PROCESSOR_REFERENCE for claim in extraction.claims)
    assert ledger.atoms_for_cell(description) == frozenset(
        atom_id for claim in extraction.claims for atom_id in claim.atom_ids
    )


def test_description_preserves_numeric_cluster_without_corroboration() -> None:
    description = _cell(
        "Merchant 123456",
        1,
        bbox=(50.0, 30.0, 99.0, 40.0),
        words=(
            _word("Merchant", 50.0, 68.0),
            _word("123456", 78.0, 99.0),
        ),
    )
    row = _row(_cell("01/02/2026", 0), description, _cell("10.00", 2))
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (row,),
    )
    ledger = EvidenceLedger.from_rows((row,))
    numeric_ids = frozenset(atom.atom_id for atom in ledger.atoms if atom.text == "123456")

    extraction = extract_description((row,), region, None, ledger)
    validation = ledger.validate_claims(extraction.claims)

    assert extraction.value == "Merchant 123456"
    assert not numeric_ids & validation.unclaimed_atom_ids


def _repeated_numeric_description_rows(
    second_reference: str,
    *,
    second_reference_x: float = 78.0,
) -> tuple[Row, Row, Cell, Cell]:
    first_description = _cell(
        "Merchant 1234567",
        1,
        30.0,
        bbox=(50.0, 30.0, 105.0, 40.0),
        words=(
            _word("Merchant", 50.0, 68.0, 30.0),
            _word("1234567", 78.0, 99.0, 30.0),
        ),
    )
    second_description = _cell(
        f"Market {second_reference}",
        1,
        50.0,
        bbox=(50.0, 50.0, max(105.0, second_reference_x + 21.0), 60.0),
        words=(
            _word("Market", 50.0, 68.0, 50.0),
            _word(
                second_reference,
                second_reference_x,
                second_reference_x + 21.0,
                50.0,
            ),
        ),
    )
    return (
        _row(_cell("01/02/2026", 0, 30.0), first_description, _cell("10.00", 2, 30.0)),
        _row(_cell("02/02/2026", 0, 50.0), second_description, _cell("20.00", 2, 50.0)),
        first_description,
        second_description,
    )


def test_description_preserves_repeated_aligned_numeric_cluster() -> None:
    first, second, _, _ = _repeated_numeric_description_rows("1234567")
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (first, second),
    )
    ledger = EvidenceLedger.from_rows((first,))
    atom_id_by_text = {atom.text: atom.atom_id for atom in ledger.atoms}

    assert extract_description((first,), region, None, ledger) == DescriptionExtraction(
        "Merchant 1234567",
        (
            EvidenceClaim(
                SemanticOwner.DESCRIPTION,
                frozenset((atom_id_by_text["Merchant"], atom_id_by_text["1234567"])),
            ),
        ),
        (),
    )


def test_description_preserves_currency_shaped_primary_and_numeric_text() -> None:
    descriptions: list[Cell] = []
    rows: list[Row] = []
    for y, raw_date in ((30.0, "01/02/2026"), (50.0, "02/02/2026")):
        description = _cell(
            "USD 1234567",
            1,
            y,
            bbox=(50.0, y, 105.0, y + 10.0),
            words=(
                _word("USD", 50.0, 68.0, y),
                _word("1234567", 78.0, 99.0, y),
            ),
        )
        descriptions.append(description)
        rows.append(
            _row(
                _cell(raw_date, 0, y),
                description,
                _cell("10.00", 2, y),
            )
        )
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        tuple(rows),
    )
    ledger = EvidenceLedger.from_rows((rows[0],))
    numeric_ids = frozenset(atom.atom_id for atom in ledger.atoms if atom.text == "1234567")

    extraction = extract_description((rows[0],), region, None, ledger)

    assert all(claim.owner is not SemanticOwner.PROCESSOR_REFERENCE for claim in extraction.claims)
    assert extraction.value == "USD 1234567"
    assert not numeric_ids & ledger.validate_claims(extraction.claims).unclaimed_atom_ids


def _processor_anchor_and_numeric_rows(
    *,
    anchor_primary: str = "Market",
    anchor_reference: str = ".PROCESSOR",
    anchor_reference_x: float = 78.0,
    anchor_diagnostics: tuple[str, ...] = (),
    external_anchor: bool = True,
    external_source_text: str | None = None,
    numeric_primary: str = "Merchant",
    positioned_external: bool = True,
) -> tuple[Row, Row, Cell]:
    anchor_description = _cell(
        f"{anchor_primary} {anchor_reference}",
        1,
        30.0,
        bbox=(50.0, 30.0, max(105.0, anchor_reference_x + 21.0), 40.0),
        words=(
            _word(anchor_primary, 50.0, 68.0, 30.0),
            _word(
                anchor_reference,
                anchor_reference_x,
                anchor_reference_x + 21.0,
                30.0,
            ),
        ),
    )
    numeric_description = _cell(
        f"{numeric_primary} 7654321",
        1,
        50.0,
        bbox=(50.0, 50.0, 105.0, 60.0),
        words=(
            _word(numeric_primary, 50.0, 68.0, 50.0),
            _word("7654321", 78.0, 99.0, 50.0),
        ),
    )
    external_text = anchor_reference.removeprefix(".").removeprefix("@")
    positioned_external_text = external_source_text or external_text
    external_cell = _cell(
        external_text,
        2,
        30.0,
        words=(
            (_word(positioned_external_text, 100.0, 140.0, 30.0),) if positioned_external else ()
        ),
    )
    return (
        _row(
            _cell("01/02/2026", 0, 30.0),
            anchor_description,
            *((external_cell,) if external_anchor else ()),
            _cell("10.00", 3, 30.0),
            diagnostics=anchor_diagnostics,
        ),
        _row(
            _cell("02/02/2026", 0, 50.0),
            numeric_description,
            _cell("20.00", 3, 50.0),
        ),
        numeric_description,
    )


def test_description_preserves_numeric_cluster_despite_external_reference_anchor() -> None:
    anchor, numeric, numeric_description = _processor_anchor_and_numeric_rows()
    region = _region(
        (
            ColumnRole.DATE,
            ColumnRole.DESCRIPTION,
            ColumnRole.UNKNOWN,
            ColumnRole.AMOUNT,
        ),
        (anchor, numeric),
    )
    ledger = EvidenceLedger.from_rows((numeric,))
    numeric_ids = frozenset(atom.atom_id for atom in ledger.atoms if atom.text == "7654321")

    extraction = extract_description((numeric,), region, None, ledger)

    assert extraction.value == "Merchant 7654321"
    assert extraction.claims == (_claim(SemanticOwner.DESCRIPTION, ledger, numeric_description),)
    assert not (numeric_ids & ledger.validate_claims(extraction.claims).unclaimed_atom_ids)
    assert ledger.atoms_for_cell(numeric_description) == frozenset(
        atom_id for claim in extraction.claims for atom_id in claim.atom_ids
    )


def test_description_preserves_reference_anchor_inside_field() -> None:
    anchor, numeric, _ = _processor_anchor_and_numeric_rows()
    region = _region(
        (
            ColumnRole.DATE,
            ColumnRole.DESCRIPTION,
            ColumnRole.UNKNOWN,
            ColumnRole.AMOUNT,
        ),
        (anchor, numeric),
    )
    ledger = EvidenceLedger.from_rows((anchor,))
    anchor_ids = frozenset(atom.atom_id for atom in ledger.atoms if atom.text == ".PROCESSOR")

    extraction = extract_description((anchor,), region, None, ledger)

    assert extraction.value == "Market .PROCESSOR"
    assert extraction.claims == (_claim(SemanticOwner.DESCRIPTION, ledger, anchor.cells[1]),)
    assert not (anchor_ids & ledger.validate_claims(extraction.claims).unclaimed_atom_ids)


@pytest.mark.parametrize(
    (
        "anchor_primary",
        "anchor_reference",
        "anchor_reference_x",
        "anchor_diagnostics",
        "external_anchor",
        "external_source_text",
        "numeric_primary",
        "positioned_external",
    ),
    (
        ("Market", "PROCESSOR", 78.0, (), True, None, "Merchant", True),
        ("Market", ".PROCESSOR", 105.0, (), True, None, "Merchant", True),
        (
            "Market",
            ".PROCESSOR",
            78.0,
            ("subordinate_detail_continuation",),
            True,
            None,
            "Merchant",
            True,
        ),
        ("Market", ".PROCESSOR", 78.0, (), False, None, "Merchant", True),
        ("USD", ".PROCESSOR", 78.0, (), True, None, "Merchant", True),
        ("Market", ".PROCESSOR", 78.0, (), True, None, "USD", True),
        ("Market", ".PROCESSOR", 78.0, (), True, None, "Merchant", False),
        ("Market", ".PROCESSOR", 78.0, (), True, "OTHER", "Merchant", True),
        ("Market", ".USD", 78.0, (), True, None, "Merchant", True),
    ),
    ids=(
        "untyped-anchor",
        "misaligned-anchor",
        "structural-anchor",
        "unbacked-anchor",
        "typed-anchor-primary",
        "typed-numeric-primary",
        "cell-text-external",
        "mismatched-external",
        "financial-external",
    ),
)
def test_description_preserves_numeric_field_regardless_of_external_anchor(
    anchor_primary: str,
    anchor_reference: str,
    anchor_reference_x: float,
    anchor_diagnostics: tuple[str, ...],
    external_anchor: bool,
    external_source_text: str | None,
    numeric_primary: str,
    positioned_external: bool,
) -> None:
    anchor, numeric, _ = _processor_anchor_and_numeric_rows(
        anchor_primary=anchor_primary,
        anchor_reference=anchor_reference,
        anchor_reference_x=anchor_reference_x,
        anchor_diagnostics=anchor_diagnostics,
        external_anchor=external_anchor,
        external_source_text=external_source_text,
        numeric_primary=numeric_primary,
        positioned_external=positioned_external,
    )
    region = _region(
        (
            ColumnRole.DATE,
            ColumnRole.DESCRIPTION,
            ColumnRole.UNKNOWN,
            ColumnRole.AMOUNT,
        ),
        (anchor, numeric),
    )
    ledger = EvidenceLedger.from_rows((numeric,))
    numeric_ids = frozenset(atom.atom_id for atom in ledger.atoms if atom.text == "7654321")

    extraction = extract_description((numeric,), region, None, ledger)

    assert all(claim.owner is not SemanticOwner.PROCESSOR_REFERENCE for claim in extraction.claims)
    assert extraction.value == f"{numeric_primary} 7654321"
    assert not numeric_ids & ledger.validate_claims(extraction.claims).unclaimed_atom_ids


@pytest.mark.parametrize(
    ("second_reference", "second_reference_x"),
    (("7654321", 78.0), ("1234567", 105.0)),
    ids=("not-repeated", "misaligned"),
)
def test_description_preserves_numeric_cluster_regardless_of_other_rows(
    second_reference: str,
    second_reference_x: float,
) -> None:
    first, second, _, _ = _repeated_numeric_description_rows(
        second_reference,
        second_reference_x=second_reference_x,
    )
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (first, second),
    )
    ledger = EvidenceLedger.from_rows((first,))
    extraction = extract_description((first,), region, None, ledger)
    numeric_ids = frozenset(atom.atom_id for atom in ledger.atoms if atom.text == "1234567")

    assert all(claim.owner is not SemanticOwner.PROCESSOR_REFERENCE for claim in extraction.claims)
    assert not numeric_ids & ledger.validate_claims(extraction.claims).unclaimed_atom_ids
    assert extraction.value == "Merchant 1234567"


def test_description_preserves_all_numeric_components() -> None:
    first, second, _, _ = _repeated_numeric_description_rows("1234567")
    rogue_description = _cell(
        "Store 42 1234567",
        1,
        70.0,
        bbox=(50.0, 70.0, 115.0, 80.0),
        words=(
            _word("Store", 50.0, 68.0, 70.0),
            _word("42", 78.0, 84.0, 70.0),
            _word("1234567", 94.0, 115.0, 70.0),
        ),
    )
    rogue = _row(
        _cell("03/02/2026", 0, 70.0),
        rogue_description,
        _cell("30.00", 2, 70.0),
    )
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (first, second, rogue),
    )
    ledger = EvidenceLedger.from_rows((rogue,))
    numeric_ids = frozenset(atom.atom_id for atom in ledger.atoms if atom.text == "1234567")

    extraction = extract_description((rogue,), region, None, ledger)

    assert all(claim.owner is not SemanticOwner.PROCESSOR_REFERENCE for claim in extraction.claims)
    assert extraction.value == "Store 42 1234567"
    assert not numeric_ids & ledger.validate_claims(extraction.claims).unclaimed_atom_ids


def test_description_preserves_reference_but_excludes_owned_date_atoms() -> None:
    description = _cell(
        "Merchant 01/02/2026 123-456",
        1,
        bbox=(50.0, 30.0, 130.0, 40.0),
        words=(
            _word("Merchant", 50.0, 68.0),
            _word("01/02/2026", 82.0, 102.0),
            _word("123-456", 116.0, 130.0),
        ),
    )
    row = _row(_cell("10.00", 0), description)
    region = _region((ColumnRole.AMOUNT, ColumnRole.DESCRIPTION), (row,))
    ledger = EvidenceLedger.from_rows((row,))
    atom_id_by_text = {atom.text: atom.atom_id for atom in ledger.atoms}

    assert extract_description(
        (row,),
        region,
        None,
        ledger,
        excluded_atom_ids=frozenset((atom_id_by_text["01/02/2026"],)),
    ) == DescriptionExtraction(
        "Merchant 123-456",
        (
            EvidenceClaim(
                SemanticOwner.DESCRIPTION,
                frozenset((atom_id_by_text["Merchant"], atom_id_by_text["123-456"])),
            ),
        ),
        (),
    )


def test_description_preserves_multiple_references_inside_field() -> None:
    references = (
        _cell(
            "123-456",
            2,
            bbox=(100.0, 30.0, 119.0, 40.0),
            words=(_word("123-456", 100.0, 119.0),),
        ),
        _cell(
            "789-012",
            2,
            bbox=(121.0, 30.0, 140.0, 40.0),
            words=(_word("789-012", 121.0, 140.0),),
        ),
    )
    row, region, merchant = _description_band_with_extra_cells(references)
    ledger = EvidenceLedger.from_rows((row,))

    extraction = extract_description((row,), region, None, ledger)
    validation = ledger.validate_claims(extraction.claims)

    assert extraction == DescriptionExtraction(
        "Merchant 123-456 789-012",
        (_claim(SemanticOwner.DESCRIPTION, ledger, merchant, *references),),
        (),
    )
    assert all(
        not ledger.atoms_for_cell(reference) & validation.unclaimed_atom_ids
        for reference in references
    )


def test_description_preserves_reference_on_second_line() -> None:
    reference = _cell(
        "123-456",
        2,
        bbox=(105.0, 45.0, 128.0, 55.0),
        words=(_word("123-456", 105.0, 128.0, 45.0),),
    )
    row, region, _ = _description_band_with_extra_cell(reference)
    ledger = EvidenceLedger.from_rows((row,))

    extraction = extract_description((row,), region, None, ledger)

    assert extraction.value == "Merchant 123-456"
    assert all(claim.owner is not SemanticOwner.PROCESSOR_REFERENCE for claim in extraction.claims)


def test_description_preserves_reference_on_structural_continuation() -> None:
    reference = _cell(
        "123-456",
        2,
        bbox=(105.0, 30.0, 128.0, 40.0),
        words=(_word("123-456", 105.0, 128.0),),
    )
    row, region, _ = _description_band_with_extra_cell(reference)
    row = row.model_copy(update={"diagnostics": ("subordinate_auxiliary_continuation",)})
    region = region.model_copy(
        update={
            "rows": (row,),
            "table_schema": region.table_schema.model_copy(update={"sample_cells": row.cells}),
        }
    )
    ledger = EvidenceLedger.from_rows((row,))

    extraction = extract_description((row,), region, None, ledger)

    assert extraction.value == "Merchant 123-456"
    assert all(claim.owner is not SemanticOwner.PROCESSOR_REFERENCE for claim in extraction.claims)


@pytest.mark.parametrize(
    "typed_primary",
    ("99.00", "01/02/2026", "1/3", "USD", "12%", "+123456", "(123456)"),
)
def test_description_preserves_typed_primary_inside_field(
    typed_primary: str,
) -> None:
    reference = _cell(
        "123-456",
        2,
        bbox=(105.0, 30.0, 128.0, 40.0),
        words=(_word("123-456", 105.0, 128.0),),
    )
    row, region, primary = _description_band_with_extra_cell(
        reference,
        primary_text=typed_primary,
    )
    ledger = EvidenceLedger.from_rows((row,))

    extraction = extract_description((row,), region, None, ledger)
    validation = ledger.validate_claims(extraction.claims)

    assert all(claim.owner is not SemanticOwner.PROCESSOR_REFERENCE for claim in extraction.claims)
    assert extraction.value == f"{typed_primary} 123-456"
    assert not ledger.atoms_for_cell(primary) & validation.unclaimed_atom_ids


@pytest.mark.parametrize(
    "semantic_text",
    (
        "99.00",
        "01/02/2026",
        "1/3",
        "USD",
        "12%",
        "+123456",
        "-123456",
        "\N{MINUS SIGN}123456",
        "(123456)",
        "123456-",
    ),
)
def test_description_preserves_typed_text_inside_field_without_other_owner(
    semantic_text: str,
) -> None:
    semantic = _cell(
        semantic_text,
        2,
        bbox=(105.0, 30.0, 128.0, 40.0),
        words=(_word(semantic_text, 105.0, 128.0),),
    )
    row, region, merchant = _description_band_with_extra_cell(semantic)
    ledger = EvidenceLedger.from_rows((row,))

    assert extract_description((row,), region, None, ledger) == DescriptionExtraction(
        f"Merchant {semantic_text}",
        (_claim(SemanticOwner.DESCRIPTION, ledger, merchant, semantic),),
        (),
    )


@pytest.mark.parametrize("fragment", ("(Branch)", "-Market", "Market-", "+Cafe"))
def test_description_keeps_alphabetic_fragment_with_edge_punctuation(fragment: str) -> None:
    punctuated = _cell(
        fragment,
        2,
        bbox=(105.0, 30.0, 140.0, 40.0),
        words=(_word(fragment, 105.0, 140.0),),
    )
    row, region, merchant = _description_band_with_extra_cell(punctuated)
    ledger = EvidenceLedger.from_rows((row,))

    extraction = extract_description((row,), region, None, ledger)
    validation = ledger.validate_claims(extraction.claims)

    assert extraction.value == f"Merchant {fragment}"
    assert not ledger.atoms_for_cell(merchant) & validation.unclaimed_atom_ids
    assert not ledger.atoms_for_cell(punctuated) & validation.unclaimed_atom_ids


def test_description_splits_date_boundary_and_claims_only_residual_text() -> None:
    compound = _cell(
        "01/02/26 Merchant",
        1,
        bbox=(20.0, 30.0, 90.0, 40.0),
        words=(
            _word("01/02/26", 20.0, 48.0),
            _word("Merchant", 52.0, 90.0),
        ),
    )
    row = _row(compound, _cell("4.00", 2))
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (row,),
    )
    ledger = EvidenceLedger.from_rows((row,))
    merchant_ids = frozenset(atom.atom_id for atom in ledger.atoms if atom.text == "Merchant")

    assert extract_description((row,), region, _year_context(), ledger) == DescriptionExtraction(
        "Merchant",
        (EvidenceClaim(SemanticOwner.DESCRIPTION, merchant_ids),),
        (),
    )


def test_description_continuation_preserves_text_claim_order_and_ownership() -> None:
    description = _cell("Merchant", 1, 30.0)
    base = _row(_cell("01/02/2026", 0), description, _cell("10.00", 2))
    continuation_cell = _cell("IRELAND", 1, 41.0)
    continuation = _row(continuation_cell)
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (base, continuation),
    )
    ledger = EvidenceLedger.from_rows((base, continuation))

    assert is_description_continuation(continuation, base, region)
    assert extract_description((base, continuation), region, None, ledger) == DescriptionExtraction(
        "Merchant IRELAND",
        (
            _claim(SemanticOwner.DESCRIPTION, ledger, description),
            _claim(SemanticOwner.DESCRIPTION, ledger, continuation_cell),
        ),
        (),
    )


def test_description_column_only_continuation_is_owned_without_boundary_fallback() -> None:
    base = _row(
        _cell("01/02/2026", 0),
        _cell("Merchant", 1),
        _cell("10.00", 3),
    )
    continuation = _row(
        _cell("IRELAND", 1, 41.0),
        _cell("note", 2, 41.0),
    )
    region = _region(
        (
            ColumnRole.DATE,
            ColumnRole.DESCRIPTION,
            ColumnRole.UNKNOWN,
            ColumnRole.AMOUNT,
        ),
        (base, continuation),
    )

    assert is_description_continuation(continuation, base, region)


@pytest.mark.parametrize("merchant_suffix", ("", " 42"))
def test_description_preserves_repeated_punctuation_prefixed_reference(
    merchant_suffix: str,
) -> None:
    rows: list[Row] = []
    descriptions: list[Cell] = []
    for raw_date, y in (("20/06/2026", 30.0), ("25/06/2026", 50.0)):
        external = _cell(
            "OPENAI",
            1,
            y,
            words=(_word("OPENAI", 50.0, 70.0, y),),
        )
        description = _cell(
            f"*CHATGPT{merchant_suffix} .OPENAI",
            2,
            y,
            words=tuple(
                word
                for word in (
                    _word("*CHATGPT", 100.0, 125.0, y),
                    _word("42", 126.0, 130.0, y) if merchant_suffix else None,
                    _word(".OPENAI", 141.0, 149.0, y),
                )
                if word is not None
            ),
        )
        descriptions.append(description)
        rows.append(
            _row(
                _cell("10.00", 0, y),
                external,
                description,
                _cell(raw_date, 3, y),
            )
        )
    region = _region(
        (
            ColumnRole.AMOUNT,
            ColumnRole.ORIGINAL_AMOUNT,
            ColumnRole.DESCRIPTION,
            ColumnRole.DATE,
        ),
        tuple(rows),
    )
    ledger = EvidenceLedger.from_rows((rows[0],))
    description_ids = ledger.atoms_for_cell(descriptions[0])

    assert extract_description((rows[0],), region, None, ledger) == DescriptionExtraction(
        f"*CHATGPT{merchant_suffix} .OPENAI",
        (EvidenceClaim(SemanticOwner.DESCRIPTION, description_ids),),
        (),
    )


def test_description_recovers_boundary_cluster_from_adjacent_unknown_column() -> None:
    unknown = _cell(
        "Category SUFFIX",
        0,
        bbox=(0.0, 30.0, 49.0, 40.0),
        words=(
            _word("Category", 2.0, 20.0),
            _word("SUFFIX", 42.0, 49.0),
        ),
    )
    description = _cell(
        "Merchant",
        1,
        words=(_word("Merchant", 50.0, 80.0),),
    )
    row = _row(unknown, description, _cell("10.00", 2))
    region = _region(
        (ColumnRole.UNKNOWN, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (row,),
    )
    ledger = EvidenceLedger.from_rows((row,))
    category_ids = frozenset(atom.atom_id for atom in ledger.atoms if atom.text == "Category")
    description_ids = frozenset(
        atom.atom_id for atom in ledger.atoms if atom.text in {"SUFFIX", "Merchant"}
    )

    assert extract_description((row,), region, None, ledger) == DescriptionExtraction(
        "SUFFIX Merchant",
        (
            EvidenceClaim(SemanticOwner.ANCILLARY, category_ids),
            EvidenceClaim(SemanticOwner.DESCRIPTION, description_ids),
        ),
        (),
    )


@pytest.mark.parametrize("mirror", (False, True))
@pytest.mark.parametrize(
    ("header_half_width", "merchant_start", "separator", "edge_owner"),
    (
        pytest.param(10, 47, False, SemanticOwner.DESCRIPTION, id="close-fragment"),
        pytest.param(10, 47, True, SemanticOwner.ANCILLARY, id="ruled-column"),
        pytest.param(18, 47, False, SemanticOwner.ANCILLARY, id="under-neighbor-header"),
        pytest.param(10, 53, False, None, id="distant"),
    ),
)
def test_description_respects_evidence_at_header_midpoint(
    mirror: bool,
    header_half_width: float,
    merchant_start: float,
    separator: bool,
    edge_owner: SemanticOwner | None,
) -> None:
    # The header centers imply a boundary at x=45, just beyond Edge.
    def span(left: float, right: float) -> tuple[float, float]:
        return (90.0 - right, 90.0 - left) if mirror else (left, right)

    def positioned(text: str, left: float, right: float, y: float) -> Cell:
        x0, x1 = span(left, right)
        return _cell(text, 0, bbox=(x0, y, x1, y + 10))

    headers = (
        positioned("Type", 20 - header_half_width, 20 + header_half_width, 10),
        positioned("Merchant", 55, 85, 10),
    )
    neighbor = positioned("Other Edge", 10, 44, 30).model_copy(
        update={"words": (_word("Other", *span(10, 22)), _word("Edge", *span(34, 44)))}
    )
    merchant = positioned("Store", merchant_start, 85, 30).model_copy(
        update={"words": (_word("Store", *span(merchant_start, 85)),)}
    )
    row = _row(neighbor, merchant)
    schema = infer_column_roles(headers, row.cells)
    if separator:
        columns = tuple(
            col.model_copy(update={"diagnostics": (*col.diagnostics, "vector_separator_support")})
            for col in schema.columns
        )
        schema = schema.model_copy(update={"columns": columns})
    region = _region((ColumnRole.UNKNOWN, ColumnRole.DESCRIPTION), (row,)).model_copy(
        update={"header": _row(*headers), "table_schema": schema}
    )
    ledger = EvidenceLedger.from_rows((row,))
    result = extract_description((row,), region, None, ledger)

    complete = "Store Edge" if mirror else "Edge Store"
    assert result.value == (complete if edge_owner is SemanticOwner.DESCRIPTION else "Store")
    expected = {
        "Store": SemanticOwner.DESCRIPTION,
        "Edge": edge_owner,
        "Other": SemanticOwner.ANCILLARY if edge_owner is not None else None,
    }
    for atom in ledger.atoms:
        owners = [claim.owner for claim in result.claims if atom.atom_id in claim.atom_ids]
        owner = expected[atom.text]
        assert owners == ([owner] if owner is not None else [])


@pytest.mark.parametrize("indicator", ("Q", "7", "USD"))
@pytest.mark.parametrize("inside_field", (False, True))
def test_description_respects_positioned_indicator_column(
    indicator: str, inside_field: bool
) -> None:
    indicator_x = 52.0 if inside_field else 32.0
    description = _cell(
        f"{indicator} North Shop",
        1,
        bbox=(indicator_x, 30.0, 90.0, 40.0),
        words=(
            _word(indicator, indicator_x, indicator_x + 4.0),
            _word("North Shop", 60.0, 90.0),
        ),
    )
    row = _row(description, _cell("10.00", 2))
    region = _region(
        (ColumnRole.UNKNOWN, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (row,),
    )
    ledger = EvidenceLedger.from_rows((row,))

    result = extract_description((row,), region, None, ledger)

    assert result.value == (f"{indicator} North Shop" if inside_field else "North Shop")
    indicator_ids = frozenset(atom.atom_id for atom in ledger.atoms if atom.text == indicator)
    owners = {claim.owner for claim in result.claims if claim.atom_ids & indicator_ids}
    assert owners == {SemanticOwner.DESCRIPTION if inside_field else SemanticOwner.ANCILLARY}


def test_description_preserves_owned_continuation_clusters_in_order() -> None:
    description = _cell("Merchant", 1, 30.0)
    base = _row(_cell("01/02/2026", 0), description, _cell("10.00", 2))
    continuation_cell = _cell(
        "ALPHA BETA",
        1,
        41.0,
        words=(
            _word("ALPHA", 50.0, 60.0, 41.0),
            _word("BETA", 80.0, 90.0, 41.0),
        ),
    )
    continuation = _row(
        continuation_cell,
        diagnostics=("subordinate_auxiliary_continuation",),
    )
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (base, continuation),
    )
    ledger = EvidenceLedger.from_rows((base, continuation))

    assert is_description_continuation(continuation, base, region)
    assert extract_description((base, continuation), region, None, ledger) == DescriptionExtraction(
        "Merchant ALPHA BETA",
        (
            _claim(SemanticOwner.DESCRIPTION, ledger, description),
            _claim(SemanticOwner.DESCRIPTION, ledger, continuation_cell),
        ),
        (),
    )


@pytest.mark.parametrize(
    ("raw_text", "expected"),
    (
        (
            'בע " מ',
            "בע״מ",
        ),
        (") ה", "(ה)"),
    ),
)
def test_description_preserves_merchant_punctuation(raw_text: str, expected: str) -> None:
    description = _cell(raw_text, 1)
    row = _row(_cell("24/06/2026", 0), description, _cell("10.00", 2))
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (row,),
    )
    ledger = EvidenceLedger.from_rows((row,))

    assert extract_description((row,), region, None, ledger) == DescriptionExtraction(
        expected,
        (_claim(SemanticOwner.DESCRIPTION, ledger, description),),
        (),
    )


def test_description_preserves_empty_result_and_ordered_diagnostic() -> None:
    row = _row(_cell("24/06/2026", 0), _cell("10.00", 2))
    region = _region(
        (ColumnRole.DATE, ColumnRole.DESCRIPTION, ColumnRole.AMOUNT),
        (row,),
    )

    assert extract_description(
        (row,),
        region,
        None,
        EvidenceLedger.from_rows((row,)),
    ) == DescriptionExtraction(None, (), ("missing_description_cell",))


@pytest.mark.parametrize("extra_role", (ColumnRole.DATE, ColumnRole.AMOUNT, ColumnRole.UNKNOWN))
def test_split_merchant_continuation_rejects_unowned_extra_column(extra_role: ColumnRole) -> None:
    base = _row(_cell("Merchant", 0), _cell("10.00", 2))
    continuation = _row(
        _cell("WEST", 0, 41.0, bbox=(0.0, 41.0, 12.0, 51.0)),
        _cell("123456", 0, 41.0, bbox=(25.0, 41.0, 40.0, 51.0)),
        _cell("extra", 1, 41.0),
    )
    region = _region(
        (ColumnRole.DESCRIPTION, extra_role, ColumnRole.AMOUNT),
        (base, continuation),
    )

    assert not is_description_continuation(continuation, base, region)
