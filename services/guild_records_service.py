from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from database.connection import get_connection


@dataclass
class RecordResult:
    success: bool
    message: str = ""


class GuildRecordsService:
    """SQLite evidence docházky, cechovních poplatků a dovolených."""

    def add_attendance(
        self, guild_id: int, user_id: int, attendance_date: date,
        points: int, note: str, created_by: int,
    ) -> RecordResult:
        if not -100 <= points <= 100:
            return RecordResult(False, "Body musí být v rozmezí -100 až 100.")
        if len(note) > 500:
            return RecordResult(False, "Poznámka může mít nejvýše 500 znaků.")
        connection = get_connection()
        try:
            connection.execute(
                """INSERT INTO attendance_records
                   (guild_id, user_id, attendance_date, points, note, created_by)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (guild_id, user_id, attendance_date.isoformat(), points, note.strip(), created_by),
            )
            connection.commit()
            return RecordResult(True, "Docházka byla zapsána.")
        finally:
            connection.close()

    def add_fee(
        self, guild_id: int, user_id: int, period: str,
        amount_cents: int, paid: bool, note: str, created_by: int,
    ) -> RecordResult:
        period = period.strip()
        if not period or len(period) > 30:
            return RecordResult(False, "Období musí mít 1 až 30 znaků.")
        if amount_cents < 0:
            return RecordResult(False, "Částka nesmí být záporná.")
        if len(note) > 500:
            return RecordResult(False, "Poznámka může mít nejvýše 500 znaků.")
        connection = get_connection()
        try:
            connection.execute(
                """INSERT INTO guild_fees
                   (guild_id, user_id, period, amount_cents, paid, note, created_by, paid_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, CASE WHEN ? = 1 THEN CURRENT_TIMESTAMP END)
                   ON CONFLICT(guild_id, user_id, period) DO UPDATE SET
                     amount_cents = excluded.amount_cents, paid = excluded.paid,
                     note = excluded.note, created_by = excluded.created_by,
                     paid_at = excluded.paid_at""",
                (guild_id, user_id, period, amount_cents, int(paid), note.strip(), created_by, int(paid)),
            )
            connection.commit()
            return RecordResult(True, "Poplatek byl uložen.")
        finally:
            connection.close()

    def add_vacation(
        self, guild_id: int, user_id: int, days: int, reason: str = ""
    ) -> RecordResult:
        if not 1 <= days <= 365:
            return RecordResult(False, "Délka dovolené musí být 1 až 365 dní.")
        if len(reason) > 500:
            return RecordResult(False, "Důvod může mít nejvýše 500 znaků.")
        starts_on = date.today()
        ends_on = starts_on + timedelta(days=days - 1)
        connection = get_connection()
        try:
            connection.execute(
                """INSERT INTO vacations
                   (guild_id, user_id, starts_on, ends_on, reason)
                   VALUES (?, ?, ?, ?, ?)""",
                (guild_id, user_id, starts_on.isoformat(), ends_on.isoformat(), reason.strip()),
            )
            connection.commit()
            return RecordResult(True, f"Dovolená je zapsaná do {ends_on.isoformat()}.")
        finally:
            connection.close()

    def get_active_vacation(self, guild_id: int, user_id: int):
        today = date.today().isoformat()
        connection = get_connection()
        try:
            return connection.execute(
                """SELECT * FROM vacations
                   WHERE guild_id = ? AND user_id = ?
                     AND starts_on <= ? AND ends_on >= ?
                   ORDER BY ends_on DESC LIMIT 1""",
                (guild_id, user_id, today, today),
            ).fetchone()
        finally:
            connection.close()

    def get_summary(self, guild_id: int, user_id: int):
        connection = get_connection()
        try:
            attendance = connection.execute(
                """SELECT COALESCE(SUM(points), 0) AS points, COUNT(*) AS records
                   FROM attendance_records WHERE guild_id = ? AND user_id = ?""",
                (guild_id, user_id),
            ).fetchone()
            fees = connection.execute(
                """SELECT COUNT(*) AS total,
                          COALESCE(SUM(CASE WHEN paid = 1 THEN 1 ELSE 0 END), 0) AS paid,
                          COALESCE(SUM(CASE WHEN paid = 0 THEN amount_cents ELSE 0 END), 0) AS debt
                   FROM guild_fees WHERE guild_id = ? AND user_id = ?""",
                (guild_id, user_id),
            ).fetchone()
            return attendance, fees
        finally:
            connection.close()
