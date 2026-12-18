import pytest

from backend.reader import read_logs

def test_read_logs():
    resultado = read_logs("data/sample.log")
    assert len(resultado) == 6
    assert resultado[0] == "2026-12-18 10:00:00 INFO Login successful user=arthur ip=192.168.1.10"


def test_read_empty_file(tmp_path):
    arquivo = tmp_path / "empty.log"
    arquivo.write_text("", encoding="utf-8")

    resultado = read_logs(arquivo)

    assert resultado == []


def test_ignore_empty_lines(tmp_path):
    arquivo = tmp_path / "blank_lines.log"
    arquivo.write_text("log1\n\nlog2\n   \nlog3\n", encoding="utf-8")

    resultado = read_logs(arquivo)

    assert resultado == ["log1", "log2", "log3"]


def test_strip_whitespace(tmp_path):
    arquivo = tmp_path / "whitespace.log"
    arquivo.write_text("   log1   \n   log2   \n", encoding="utf-8")

    resultado = read_logs(arquivo)

    assert resultado == ["log1", "log2"]


def test_file_not_found(tmp_path):
    arquivo = tmp_path / "not_found.log"
    with pytest.raises(FileNotFoundError):
        read_logs(arquivo)