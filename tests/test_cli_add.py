"""Tests for the `rag-cli add` command's file-type check."""

from click.testing import CliRunner

from src import cli as cli_module


def test_unsupported_single_file_is_refused_early(tmp_path, monkeypatch):
    """A .txt file is refused with a clear message, before the store is opened."""

    def fail_if_opened(*args, **kwargs):
        raise AssertionError("the vector store should not be opened")

    monkeypatch.setattr("src.vector_store.VectorStore", fail_if_opened)
    note = tmp_path / "note.txt"
    note.write_text("Plain text is not supported.")

    result = CliRunner().invoke(cli_module.cli, ["add", str(note)])

    assert result.exit_code == 1
    assert "Unsupported file type: .txt (note.txt)" in result.output
    assert "Supported formats: " in result.output
    assert ".txt" not in result.output.split("Supported formats: ")[1]


def test_file_without_extension_is_refused(tmp_path, monkeypatch):
    monkeypatch.setattr("src.vector_store.VectorStore", None)
    readme = tmp_path / "README"
    readme.write_text("No extension.")

    result = CliRunner().invoke(cli_module.cli, ["add", str(readme)])

    assert result.exit_code == 1
    assert "Unsupported file type: (no extension) (README)" in result.output
