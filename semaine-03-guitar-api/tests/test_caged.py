from caged import compute_frets, get_shape, library_groups, list_chord_types


def test_c_major_e_shape():
    shape = get_shape("M", "E")
    assert shape is not None
    assert compute_frets(0, shape) == [8, 10, 10, 9, 8, 8]


def test_open_e_major_e_shape():
    shape = get_shape("M", "E")
    assert shape is not None
    assert compute_frets(4, shape) == [0, 2, 2, 1, 0, 0]


def test_open_e9_e_shape():
    shape = get_shape("9", "E")
    assert shape is not None
    assert compute_frets(4, shape) == [0, 2, 0, 1, 0, 2]


def test_open_cadd9_c_shape():
    shape = get_shape("add9", "C")
    assert shape is not None
    assert compute_frets(0, shape) == [-1, 3, 2, 0, 3, 0]


def test_ninth_types_are_listed():
    keys = {t["key"] for t in list_chord_types()}
    assert {"9", "maj9", "m9", "add9", "madd9"} <= keys


def test_half_diminished_english_label_and_open_d():
    from i18n import chord_label

    listed = next(t for t in list_chord_types("en") if t["key"] == "m7b5")
    assert listed["label"] == "Demi-diminué"
    assert chord_label("m7b5", "fr") == "Demi-diminué"
    assert listed["intervals"] == [0, 3, 6, 10]
    assert set(listed["positions"]) == {"C", "A", "G", "E", "D"}

    shape = get_shape("m7b5", "D")
    assert shape is not None
    assert compute_frets(2, shape) == [-1, -1, 0, 1, 1, 1]

    groups = library_groups("en")
    sevenths = next(group for group in groups if group["title"] == "Sevenths")
    assert "m7b5" in sevenths["keys"]


def test_half_diminished_shapes_only_use_chord_tones():
    open_strings = [4, 9, 2, 7, 11, 4]
    intervals = {0, 3, 6, 10}
    for position in ("C", "A", "G", "E", "D"):
        shape = get_shape("m7b5", position)
        assert shape is not None
        for root_pc in range(12):
            frets = compute_frets(root_pc, shape)
            sounded = [
                (open_strings[index] + fret) % 12
                for index, fret in enumerate(frets)
                if fret != -1
            ]
            assert sounded, position
            assert root_pc in sounded
            assert {(note - root_pc) % 12 for note in sounded} <= intervals


def test_dim_has_fewer_positions_than_major():
    major = next(t for t in list_chord_types() if t["key"] == "M")
    dim = next(t for t in list_chord_types() if t["key"] == "dim")
    assert len(dim["positions"]) < len(major["positions"])
