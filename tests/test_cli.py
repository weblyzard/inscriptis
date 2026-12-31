"""
Tests the Inscriptis CLI client.
"""

import os
import subprocess
import sys
from io import StringIO
from json import loads
from pathlib import Path
from unittest.mock import Mock, call, mock_open, patch

import pytest
import requests

from inscriptis.cli.inscript import cli
from inscriptis.model.config import DEFAULT_MAX_TABLE_OUTPUT_SIZE
from inscriptis.model.table import TableOutputLimitError

INPUT_DATA = """<html><body>Hello <b>World</b>!</body></html>"""


def test_cli_read_from_stdin(monkeypatch, capsys):
    """Test converting HTML from standard input with the command line client."""
    # Use monkeypatch to replace the 'input' function
    monkeypatch.setattr("sys.argv", ["inscript"])
    monkeypatch.setattr("sys.stdin", StringIO(INPUT_DATA))
    cli()

    # Capture the printed output
    captured = capsys.readouterr()
    assert captured.out.strip() == "Hello World!"


def test_cli_read_from_stdin_write_to_file(monkeypatch, capsys):
    """Test converting HTML from standard input with the command line client and
    writing it to a file."""
    # Use monkeypatch to replace the 'input' function
    monkeypatch.setattr("sys.argv", ["inscript", "--output", "test.txt"])
    monkeypatch.setattr("sys.stdin", StringIO(INPUT_DATA))
    with patch("pathlib.Path.open", create=True) as mock_file:
        cli()

    # Capture the printed output
    captured = capsys.readouterr()
    assert captured.out.strip() == ""
    # Capture the test written to the mock output file
    assert call().__enter__().write("Hello World!") in mock_file.mock_calls


def test_cli_read_from_file(monkeypatch, capsys):
    """Test converting HTML from a file with the command line client."""
    # Use monkeypatch to replace the 'input' function
    monkeypatch.setattr("sys.argv", ["inscript", "test.html"])
    monkeypatch.setattr("pathlib.Path.is_file", lambda _: True)
    monkeypatch.setattr("pathlib.Path.open", mock_open(read_data=INPUT_DATA))
    cli()

    # Capture the printed outputinsc
    captured = capsys.readouterr()
    assert captured.out.strip() == "Hello World!"


def test_cli_read_from_url(monkeypatch, capsys):
    """Test converting HTML from an URL with the command line client."""
    # Use monkeypatch to replace the 'input' function
    monkeypatch.setattr("sys.argv", ["inscript", "https://www.fhgr.ch/test.html"])

    mock_request = Mock()
    mock_request.content = INPUT_DATA.encode("utf8")
    mock_request.encoding = "utf-8"
    mock_request.headers = {"Content-Type": "text/html; charset=utf-8"}
    monkeypatch.setattr(
        "requests.get",
        lambda url, timeout=0, headers="Inscriptis/2.7.4 (+https://inscriptis.readthedocs.io/)": mock_request,
    )
    cli()

    # Capture the printed output
    captured = capsys.readouterr()
    assert captured.out.strip() == "Hello World!"


@pytest.mark.parametrize(("timeout_value", "expected_timeout"), [("10", 10.0), ("0.25", 0.25)])
def test_cli_url_timeout(monkeypatch, timeout_value, expected_timeout):
    """Test that the command line client passes the timeout value to requests."""
    url = "https://www.fhgr.ch/test.html"
    monkeypatch.setattr("sys.argv", ["inscript", "--timeout", timeout_value, url])

    mock_request = Mock(content=INPUT_DATA.encode("utf8"), encoding="utf-8", headers={})
    mock_get = Mock(return_value=mock_request)
    monkeypatch.setattr("requests.get", mock_get)

    cli()

    assert mock_get.call_args.kwargs["timeout"] == expected_timeout


def test_cli_url_user_agent(monkeypatch):
    """Test that the --user-agent option is sent to the Web server."""
    monkeypatch.setattr("sys.argv", ["inscript", "https://www.fhgr.ch/test.html", "--user-agent", "MyBot/1.0"])
    mock_request = Mock(content=INPUT_DATA.encode("utf8"), encoding="utf-8")
    mock_get = Mock(return_value=mock_request)
    monkeypatch.setattr("requests.get", mock_get)
    cli()
    assert mock_get.call_args.kwargs["headers"]["User-Agent"] == "MyBot/1.0"


@pytest.mark.parametrize(
    ("content_type", "head", "body", "page_encoding"),
    [
        # charset declared in the page
        ("text/html", '<meta charset="utf-8">', "Zoë: 5 €", "utf-8"),
        ("text/html", "<META charset=windows-1252>", "Zoë: 5 €", "cp1252"),
        (
            "text/html",
            '<meta http-equiv="Content-Type" content="text/html; charset=shift_jis">',
            "日本語",
            "shift_jis",
        ),
        # no (usable) charset
        ("text/html", "", "Zoë: 5 €", "utf-8"),
        ("text/html", "", "Zoë", "iso-8859-1"),
        ("text/html", '<meta charset="unknown">', "Zoë: 5 €", "utf-8"),
        ("text/html", '<meta charset="utf-16">', "Zoë: 5 €", "utf-8"),
        # the charset sent by the server takes precedence
        ("text/html; charset=utf-8", "", "Zoë: 5 €", "utf-8"),
        ("text/html; Charset=ISO-8859-1", '<meta charset="utf-8">', "Zoë", "iso-8859-1"),
    ],
)
def test_cli_url_encoding(monkeypatch, capsys, content_type, head, body, page_encoding):
    """Test that Web pages are decoded with the charset of the server or page."""
    response = requests.Response()
    response.headers["Content-Type"] = content_type
    response.encoding = requests.utils.get_encoding_from_headers(response.headers)
    response._content = f"<html><head>{head}</head><body>{body}</body></html>".encode(page_encoding)
    monkeypatch.setattr("requests.get", Mock(return_value=response))

    monkeypatch.setattr("sys.argv", ["inscript", "https://www.fhgr.ch/test.html"])
    cli()
    assert capsys.readouterr().out.strip() == body

    # encoding specified by the user
    monkeypatch.setattr("sys.argv", ["inscript", "-e", page_encoding, "https://www.fhgr.ch/test.html"])
    cli()
    assert capsys.readouterr().out.strip() == body


def test_cli_annotations(monkeypatch, capsys):
    """Test annotation handling in the command line client."""
    # Prepare input data for the test
    annotation_rule_path = Path(__file__).parent / "data" / "annotation-profile-unittest.json"

    # Use monkeypatch to replace the 'input' function
    monkeypatch.setattr("sys.argv", ["inscript", "-p", "surface", "-r", str(annotation_rule_path)])
    monkeypatch.setattr("sys.stdin", StringIO(INPUT_DATA))
    cli()

    # Capture the printed json data and convert it to an object
    captured = loads(capsys.readouterr().out.strip())
    assert captured["text"].strip() == "Hello World!"
    assert captured["label"] == [[6, 11, "emphasis"]]
    assert captured["surface"] == [["emphasis", "World"]]


def test_cli_annotations_without_postprocessor(monkeypatch, capsys, tmp_path):
    """Test that annotations are written as JSON, if no postprocessor is used."""
    annotation_rule_path = Path(__file__).parent / "data" / "annotation-profile-unittest.json"
    args = ["inscript", "-r", str(annotation_rule_path)]
    expected = {"text": "Hello World!", "label": [[6, 11, "emphasis"]]}

    monkeypatch.setattr("sys.argv", args)
    monkeypatch.setattr("sys.stdin", StringIO(INPUT_DATA))
    cli()
    assert loads(capsys.readouterr().out) == expected

    output = tmp_path / "output.json"
    monkeypatch.setattr("sys.argv", [*args, "-o", str(output)])
    monkeypatch.setattr("sys.stdin", StringIO(INPUT_DATA))
    cli()
    assert loads(output.read_text(encoding="utf8")) == expected


@pytest.mark.parametrize("annotated", [False, True])
def test_cli_table_output_limit(monkeypatch, capsys, annotated):
    args = ["inscript", "--max-table-output-size", "8"]
    if annotated:
        annotation_rule_path = Path(__file__).parent / "data" / "annotation-profile-unittest.json"
        args.extend(["--annotation-rules", str(annotation_rule_path), "--postprocessor", "surface"])
    monkeypatch.setattr("sys.argv", args)
    monkeypatch.setattr("sys.stdin", StringIO("<table><tr><td>content</td></tr></table>"))
    cli()

    output = capsys.readouterr().out
    assert (loads(output)["text"] if annotated else output).strip() == "content"

    args[2] = "7"
    monkeypatch.setattr("sys.stdin", StringIO("<table><tr><td>content</td></tr></table>"))
    with pytest.raises(TableOutputLimitError):
        cli()


def test_cli_table_output_limit_default(monkeypatch):
    monkeypatch.setattr("sys.argv", ["inscript"])
    monkeypatch.setattr("sys.stdin", StringIO(INPUT_DATA))
    with patch("inscriptis.cli.inscript.get_text", return_value="") as get_text:
        cli()
    assert get_text.call_args.args[1].max_table_output_size == DEFAULT_MAX_TABLE_OUTPUT_SIZE


@pytest.mark.parametrize(
    ("limit", "error"), [("0", "positive integer"), ("-1", "positive integer"), ("invalid", "int")]
)
def test_cli_table_output_limit_invalid(monkeypatch, capsys, limit, error):
    monkeypatch.setattr("sys.argv", ["inscript", "--max-table-output-size", limit])
    with pytest.raises(SystemExit) as exit_info:
        cli()
    assert exit_info.value.code == 2
    stderr = capsys.readouterr().err
    assert "--max-table-output-size" in stderr
    assert error in stderr


def test_help(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["inscript", "--version"])

    # the cli should exit with exit code 0
    with pytest.raises(SystemExit) as exit_info:
        cli()
    assert exit_info.value.code == 0

    captured = capsys.readouterr().out
    assert captured.startswith("Inscript HTML to text conversion")
    assert "Inscript comes with ABSOLUTELY NO WARRANTY." in captured


def test_missing_input_file(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["inscript", "test.html"])
    with pytest.raises(SystemExit) as exit_info:
        cli()

    captured = capsys.readouterr()
    assert exit_info.value.code == -1
    assert captured.out.strip().startswith("ERROR: Cannot open input file")


def test_missing_annotation_file(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["inscript", "--annotation-rules", "rules.json"])
    monkeypatch.setattr("sys.stdin", StringIO(INPUT_DATA))
    with pytest.raises(SystemExit) as exit_info:
        cli()

    captured = capsys.readouterr()
    assert exit_info.value.code == -1
    assert captured.out.strip().startswith("ERROR: Cannot open annotation rule file")


def test_annotation_rules_are_read_as_utf8(tmp_path):
    """Test that annotation rules do not depend on the default encoding."""
    html_path = tmp_path / "page.html"
    html_path.write_text("<h1>Title</h1>", encoding="utf-8")

    rules_path = tmp_path / "rules.json"
    rules_path.write_text('{"h1": ["Área"]}', encoding="utf-8")

    # Disable Python's UTF-8 mode and locale coercion. On Unix, LC_ALL=C
    # ensures an ASCII default encoding. On Windows, the system ANSI
    # code page is used.
    env = {**os.environ, "LC_ALL": "C", "PYTHONCOERCECLOCALE": "0", "PYTHONUTF8": "0", "PYTHONIOENCODING": "utf-8"}

    script = "from inscriptis.cli.inscript import cli; cli()"

    result = subprocess.run(  # noqa: S603
        [
            sys.executable,
            "-c",
            script,
            str(html_path),
            "-r",
            str(rules_path),
            "-p",
            "surface",
        ],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert loads(result.stdout)["surface"][0][0] == "Área"
