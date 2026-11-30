"""Tests for the command-line interface."""

import hashlib
import os

from sqlalchemy import select

from nightlog.cli import cli
from nightlog.schema import files_table


def test_root_is_required(runner, tmp_path):
    """Test that root option is required.
    
    This test is also good for debugging issues with environmental variable leaking.
    If the runner is picking up the shell environment, this test will fail.
    """

    # Prevent inherited environment variables from satisfying required options.
    runner.env["NIGHTLOG_ROOT"] = None

    file = tmp_path / "lmi001.fits"
    file.write_bytes(b"raw file contents")
    result = runner.invoke(
        cli,
        ["ingest", str(file)]
    )

    debug_message = (
        f"\nShell root: {os.getenv('NIGHTLOG_ROOT')!r}\n"
        f"Runner root: {runner.env.get('NIGHTLOG_ROOT')!r}\n"
        f"Output:\n{result.output}"
    )
    assert result.exit_code == 2, debug_message
    assert "Missing option '--root'" in result.output, debug_message

def test_db_url_is_required(runner, tmp_path):
    """Test that database url option is required.
    
    This test is also good for debugging issues with environmental variable leaking.
    If the runner is picking up the shell environment, this test will fail.
    """

    # Prevent inherited environment variables from satisfying required options.
    runner.env["NIGHTLOG_DATABASE_URL"] = None

    file = tmp_path / "lmi001.fits"
    file.write_bytes(b"raw file contents")
    result = runner.invoke(
        cli,
        ["ingest", str(file)]
    )

    debug_message = (
        f"\nShell url: {os.getenv('NIGHTLOG_DATABASE_URL')!r}\n"
        f"Runner url: {runner.env.get('NIGHTLOG_DATABASE_URL')!r}\n"
        f"Output:\n{result.output}"
    )
    assert result.exit_code == 2, debug_message
    assert "Missing option '--database-url'" in result.output, debug_message


def test_ingest_adds_file_to_archive(runner, tmp_path, test_root):
    """Verify that ingestion stores a file in the archive."""
    file = tmp_path / "lmi001.fits"
    file.write_bytes(b"raw file contents")

    before = {
        path for path in test_root.rglob("*") if path.is_file()
    }

    result = runner.invoke(cli, ["ingest", str(file)])

    assert result.exit_code == 0, result.output

    after = {
        path for path in test_root.rglob("*") if path.is_file()
    }

    assert after - before



def test_ingest_records_file_metadata(runner, tmp_path, engine):
    """Verify that ingestion records accurate file metadata in the database."""
    source = tmp_path / "lmi001.fits"
    source.write_bytes(b"example data")

    result = runner.invoke(cli, ["ingest", str(source)])

    assert result.exit_code == 0, result.output

    with engine.connect() as connection:
        record = connection.execute(
            select(files_table)
        ).mappings().one()

    assert record["sha256"] == hashlib.sha256(
        source.read_bytes()
    ).hexdigest()
    assert record["size_bytes"] == source.stat().st_size
    assert record["original_filename"] == source.name
    assert record["stored_at"] is not None
