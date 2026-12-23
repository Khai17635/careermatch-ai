"""Explicit local storage of numeric summaries only."""

from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import URL, Column, Float, Integer, MetaData, String, Table, create_engine, select

from .engine import Match

metadata = MetaData()
summaries = Table(
    "summaries",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("utc", String),
    Column("method", String),
    Column("score", Float),
    Column("matched", Integer),
    Column("missing", Integer),
    sqlite_autoincrement=True,
)


class History:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(URL.create("sqlite", database=str(path)))
        metadata.create_all(self.engine)

    def save(self, match: Match) -> int:
        with self.engine.begin() as conn:
            row = conn.execute(
                summaries.insert().values(
                    utc=datetime.now(UTC).isoformat(timespec="seconds"),
                    method=match.method,
                    score=match.score,
                    matched=len(match.matched_required) + len(match.matched_preferred),
                    missing=len(match.missing_required) + len(match.missing_preferred),
                )
            )
            return row.inserted_primary_key[0]

    def rows(self) -> list[dict]:
        with self.engine.connect() as conn:
            return [
                dict(row)
                for row in conn.execute(
                    select(summaries).order_by(summaries.c.id.desc())
                ).mappings()
            ]

    def delete(self, row_id: int | None) -> None:
        statement = summaries.delete()
        if row_id is not None:
            statement = statement.where(summaries.c.id == row_id)
        with self.engine.begin() as conn:
            conn.exec_driver_sql("PRAGMA secure_delete=ON")
            conn.execute(statement)
