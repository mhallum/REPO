"""Nightlog command-line interface."""

from dataclasses import dataclass
from pathlib import Path

import click
from hashfs import HashFS

from nightlog.engine import make_engine
from nightlog.schema import files_table


@dataclass(frozen=True, slots=True)
class Config:
    """CLI configuration."""
    root: Path
    database_url: str

@click.group()
@click.option(
    "--root",
    type=click.Path(
        file_okay=False,
        path_type=Path,
        resolve_path=True,
    ),
    required=True,
    envvar="NIGHTLOG_ROOT",
    help="Root directory of the Nightlog archive.",
)
@click.option(
    "--database-url",
    envvar="NIGHTLOG_DATABASE_URL",
    type=str,
    required=True,
    help="SQLAlchemy database connection URL.",
)
@click.pass_context
def cli(ctx: click.Context, root: Path, database_url: str) -> None:
    """Manage an astronomical observation archive."""
    ctx.obj = Config(
        root=root,
        database_url=database_url
    )

pass_config = click.make_pass_decorator(Config)


@cli.command()
@click.argument(
    "files",
    nargs=-1,
    required=True,
    type=click.Path(
        exists=True,
        file_okay=True,
        dir_okay=False,
        readable=True,
        path_type=Path,
    ),
)
@pass_config
def ingest(config: Config, files: tuple[Path, ...]) -> None:
    """Ingest local files into the archive."""

    fs = HashFS(root= config.root)
    engine = make_engine(config.database_url)

    for path in files:
        click.echo(f"Ingesting {path.name}")
        address = fs.put(path, extension="fits")

        with engine.begin() as connection:
            connection.execute(
                files_table.insert().values(
                    sha256=address.id,
                    size_bytes=path.stat().st_size,
                    original_filename=path.name
                )
            )
