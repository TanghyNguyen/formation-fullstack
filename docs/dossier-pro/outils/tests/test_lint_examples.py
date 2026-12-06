from lint_examples import main

HEADER = "---\nactivite: 1\nexemple: 1\nservice: S\ndu: 2026-05-15\nau: 2026-07-18\n---\n"


def test_reads_utf8_bom_files(tmp_path, capsys):
    path = tmp_path / "at1-1.md"
    path.write_bytes(("\ufeff" + HEADER + "## Tâches\nJe.\n## Moyens\nR.\n## Avec qui\nSeul.\n").encode())

    main([str(path)])

    output = capsys.readouterr().out
    assert "en-tête --- manquant" not in output
    assert "Tâches : 1 mots (minimum 180)" in output


def test_reports_unreadable_and_undecodable_files(tmp_path, capsys):
    missing = tmp_path / "absent.md"
    binary = tmp_path / "binaire.md"
    binary.write_bytes(b"\xff\xfe\x00garbage")

    assert main([str(missing), str(binary)]) == 1

    output = capsys.readouterr().out
    assert "absent.md : À REVOIR\n  - absent : lecture impossible" in output
    assert "binaire.md : À REVOIR\n  - binaire : lecture impossible" in output
