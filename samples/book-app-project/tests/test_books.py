import os
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import books
import book_app
import pytest
from books import BookCollection


@pytest.fixture(autouse=True)
def use_temp_data_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Use a temporary data file for each test."""
    temp_file = tmp_path / "data.json"
    temp_file.write_text("[]")
    monkeypatch.setattr(books, "DATA_FILE", str(temp_file))


def test_add_book() -> None:
    collection = BookCollection()
    initial_count = len(collection.books)
    collection.add_book("1984", "George Orwell", 1949)
    assert len(collection.books) == initial_count + 1
    book = collection.find_book_by_title("1984")
    assert book is not None
    assert book.author == "George Orwell"
    assert book.year == 1949
    assert book.read is False


@pytest.mark.parametrize("year", [1, date.today().year])
def test_add_book_accepts_year_boundaries(year: int) -> None:
    collection = BookCollection()

    book = collection.add_book("Test Book", "Test Author", year)

    assert book.year == year
    assert len(collection.books) == 1


@pytest.mark.parametrize(
    "year",
    [0, -1, date.today().year + 1, "1949", 1949.0, True],
)
def test_add_book_rejects_invalid_years(year: object) -> None:
    collection = BookCollection()

    with pytest.raises(ValueError):
        collection.add_book("Test Book", "Test Author", year)

    assert collection.books == []


@pytest.mark.parametrize(
    ("year_input", "expected_error"),
    [
        ("", "Publication year is required."),
        ("nineteen forty-nine", "Publication year must be a whole number."),
        ("0", f"Publication year must be between 1 and {date.today().year}."),
        (
            str(date.today().year + 1),
            f"Publication year must be between 1 and {date.today().year}.",
        ),
    ],
)
def test_handle_add_rejects_invalid_year_input(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    year_input: str,
    expected_error: str,
) -> None:
    collection = BookCollection()
    responses = iter(["Test Book", "Test Author", year_input])
    monkeypatch.setattr(book_app, "collection", collection)
    monkeypatch.setattr("builtins.input", lambda _: next(responses))

    book_app.handle_add()

    assert expected_error in capsys.readouterr().out
    assert collection.books == []


def test_mark_book_as_read() -> None:
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    result = collection.mark_as_read("Dune")
    assert result is True
    book = collection.find_book_by_title("Dune")
    assert book.read is True

def test_mark_book_as_read_invalid() -> None:
    collection = BookCollection()
    result = collection.mark_as_read("Nonexistent Book")
    assert result is False

def test_remove_book() -> None:
    collection = BookCollection()
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    result = collection.remove_book("The Hobbit")
    assert result is True
    book = collection.find_book_by_title("The Hobbit")
    assert book is None

def test_remove_book_invalid() -> None:
    collection = BookCollection()
    result = collection.remove_book("Nonexistent Book")
    assert result is False
