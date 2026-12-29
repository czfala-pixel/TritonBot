from __future__ import annotations

import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import database.connection as database
import discord
from cogs.events import EventsCog
from services.event_service import EventService


class EventServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patch = patch.object(database, "DATABASE_PATH", self.database_path)
        self.path_patch.start()
        database.initialize_database()
        self.service = EventService()
        self.starts_at = datetime.now().astimezone() + timedelta(hours=2)

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    def _create_event(self, capacity: int = 2) -> int:
        return self.service.create_event(
            guild_id=1,
            channel_id=2,
            title="Testovací akce",
            starts_at=self.starts_at,
            capacity=capacity,
            created_by=10,
            target_role_id=99,
        )

    def test_create_and_read_event(self):
        event_id = self._create_event()
        event = self.service.get_event(event_id)

        self.assertIsNotNone(event)
        self.assertEqual(event["title"], "Testovací akce")
        self.assertEqual(event["target_role_id"], 99)
        self.assertIn(event_id, self.service.get_active_event_ids())

    def test_create_event_rejects_title_longer_than_100_characters(self):
        with self.assertRaises(ValueError):
            self.service.create_event(
                guild_id=1,
                channel_id=2,
                title="A" * 101,
                starts_at=self.starts_at,
                capacity=2,
                created_by=10,
            )

    def test_create_event_rejects_start_in_the_past(self):
        with self.assertRaises(ValueError):
            self.service.create_event(
                guild_id=1,
                channel_id=2,
                title="Prošlá akce",
                starts_at=datetime.now().astimezone() - timedelta(minutes=1),
                capacity=2,
                created_by=10,
            )

    def test_get_event_participants_returns_response_groups_in_order(self):
        event_id = self._create_event()
        self.service.set_participant_response(event_id, 22, "Hráč Možná", "maybe")
        self.service.set_participant_response(event_id, 20, "Hráč Jdu", "going")
        self.service.set_participant_response(
            event_id, 21, "Hráč Nejdu", "not_going"
        )

        participants = self.service.get_event_participants(event_id)

        self.assertEqual(
            [(row["user_id"], row["response"]) for row in participants],
            [(20, "going"), (22, "maybe"), (21, "not_going")],
        )

    def test_participant_response_and_capacity(self):
        event_id = self._create_event(capacity=1)

        self.assertTrue(
            self.service.set_participant_response(
                event_id, 20, "Hráč A", "going"
            ).success
        )
        full_result = self.service.set_participant_response(
            event_id, 21, "Hráč B", "going"
        )
        self.assertFalse(full_result.success)

        # Změna odpovědi existujícího účastníka nesmí vytvořit duplicitu.
        self.assertTrue(
            self.service.set_participant_response(
                event_id, 20, "Hráč A", "maybe"
            ).success
        )
        with closing(sqlite3.connect(self.database_path)) as connection:
            count = connection.execute(
                "SELECT COUNT(*) FROM event_participants WHERE event_id = ?",
                (event_id,),
            ).fetchone()[0]
        self.assertEqual(count, 1)

    def test_concurrent_rsvps_cannot_exceed_capacity(self):
        event_id = self._create_event(capacity=1)

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(
                executor.map(
                    lambda participant: self.service.set_participant_response(
                        event_id, participant, f"Hráč {participant}", "going"
                    ),
                    (20, 21),
                )
            )

        self.assertEqual(sum(result.success for result in results), 1)
        with closing(sqlite3.connect(self.database_path)) as connection:
            count = connection.execute(
                "SELECT COUNT(*) FROM event_participants WHERE event_id = ? AND response = 'going'",
                (event_id,),
            ).fetchone()[0]
        self.assertEqual(count, 1)

    def test_update_rejects_capacity_below_current_participants(self):
        event_id = self._create_event(capacity=2)
        self.service.set_participant_response(event_id, 20, "Hráč A", "going")
        result = self.service.update_event(
            event_id,
            "Upravená akce",
            self.starts_at + timedelta(hours=1),
            0,
        )
        self.assertFalse(result.success)

    def test_update_and_embed(self):
        event_id = self._create_event()
        result = self.service.update_event(
            event_id,
            "Upravený název",
            self.starts_at + timedelta(hours=1),
            5,
            target_role_id=123,
        )
        self.assertTrue(result.success)
        self.assertEqual(self.service.get_event(event_id)["title"], "Upravený název")
        self.assertEqual(self.service.get_event(event_id)["target_role_id"], 123)
        self.assertEqual(self.service.build_event_embed(event_id).title, "Upravený název")

    def test_cancel_preserves_event_and_participants(self):
        event_id = self._create_event()
        self.service.set_participant_response(event_id, 20, "Hráč A", "going")

        result = self.service.cancel_event(event_id)

        self.assertTrue(result.success)
        self.assertEqual(self.service.get_event(event_id)["status"], "cancelled")
        with closing(sqlite3.connect(self.database_path)) as connection:
            participant_count = connection.execute(
                "SELECT COUNT(*) FROM event_participants WHERE event_id = ?",
                (event_id,),
            ).fetchone()[0]
        self.assertEqual(participant_count, 1)
        self.assertNotIn(event_id, self.service.get_active_event_ids())

    def test_upcoming_events_include_active_only(self):
        active_id = self._create_event()
        cancelled_id = self._create_event()
        self.service.cancel_event(cancelled_id)

        events = self.service.get_upcoming_events(guild_id=1)

        self.assertEqual([event["id"] for event in events], [active_id])

    def test_upcoming_events_sort_by_instant_across_utc_offsets(self):
        earlier_id = self.service.create_event(
            guild_id=1,
            channel_id=2,
            title="Dřívější okamžik",
            starts_at=datetime.fromisoformat("2027-01-01T00:30:00+14:00"),
            capacity=2,
            created_by=10,
        )
        later_id = self.service.create_event(
            guild_id=1,
            channel_id=2,
            title="Pozdější okamžik",
            starts_at=datetime.fromisoformat("2027-01-01T00:15:00-12:00"),
            capacity=2,
            created_by=10,
        )

        events = self.service.get_upcoming_events(guild_id=1)

        self.assertEqual([event["id"] for event in events], [earlier_id, later_id])

    def test_reminder_delivery_is_persistent_and_unique(self):
        event_id = self._create_event()
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.execute(
                """
                INSERT INTO reminder_deliveries(event_id, reminder_type, message_id)
                VALUES (?, ?, ?)
                """,
                (event_id, "going", 555),
            )
            connection.commit()
            duplicate = connection.execute(
                """
                INSERT OR IGNORE INTO reminder_deliveries
                    (event_id, reminder_type, message_id)
                VALUES (?, ?, ?)
                """,
                (event_id, "going", 777),
            )
            self.assertEqual(duplicate.rowcount, 0)
            stored_message_id = connection.execute(
                """
                SELECT message_id FROM reminder_deliveries
                WHERE event_id = ? AND reminder_type = 'going'
                """,
                (event_id,),
            ).fetchone()[0]
        self.assertEqual(stored_message_id, 555)

    def test_delete_cascades_participants_and_reminders(self):
        event_id = self._create_event()
        self.service.set_participant_response(event_id, 20, "Hráč A", "going")
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.execute(
                "INSERT INTO reminder_deliveries(event_id, reminder_type) VALUES (?, ?)",
                (event_id, "going"),
            )
            connection.commit()

        self.assertTrue(self.service.delete_event(event_id).success)
        with closing(sqlite3.connect(self.database_path)) as connection:
            participants = connection.execute(
                "SELECT COUNT(*) FROM event_participants WHERE event_id = ?",
                (event_id,),
            ).fetchone()[0]
            reminders = connection.execute(
                "SELECT COUNT(*) FROM reminder_deliveries WHERE event_id = ?",
                (event_id,),
            ).fetchone()[0]
        self.assertEqual(participants, 0)
        self.assertEqual(reminders, 0)


class EventsAuthorizationIntegrationTests(unittest.TestCase):
    """Integrační testy oprávnění mezi databází akcí a EventsCog."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test.sqlite3"
        self.path_patch = patch.object(database, "DATABASE_PATH", self.database_path)
        self.path_patch.start()
        database.initialize_database()
        self.service = EventService()
        self.event_id = self.service.create_event(
            guild_id=123,
            channel_id=456,
            title="Integrační test akce",
            starts_at=datetime.now().astimezone() + timedelta(hours=2),
            capacity=5,
            created_by=10,
        )

    def tearDown(self):
        self.path_patch.stop()
        self.temp_dir.cleanup()

    @staticmethod
    def _interaction(user_id: int, guild_id: int = 123, manage_guild: bool = False):
        member = MagicMock(spec=discord.Member)
        member.id = user_id
        member.guild_permissions.manage_guild = manage_guild
        return SimpleNamespace(guild_id=guild_id, user=member)

    def test_event_creator_is_allowed_without_manage_server(self):
        interaction = self._interaction(user_id=10, manage_guild=False)

        result = EventsCog._check_event_access(
            interaction,
            self.service.get_event(self.event_id),
        )

        self.assertIsNone(result)

    def test_manage_server_member_is_allowed_for_someone_elses_event(self):
        interaction = self._interaction(user_id=20, manage_guild=True)

        result = EventsCog._check_event_access(
            interaction,
            self.service.get_event(self.event_id),
        )

        self.assertIsNone(result)

    def test_regular_member_is_denied_for_someone_elses_event(self):
        interaction = self._interaction(user_id=20, manage_guild=False)

        result = EventsCog._check_event_access(
            interaction,
            self.service.get_event(self.event_id),
        )

        self.assertEqual(
            result,
            "Akci může upravit nebo smazat pouze její autor nebo vedení serveru.",
        )

    def test_manage_server_member_from_another_guild_is_denied(self):
        interaction = self._interaction(
            user_id=20,
            guild_id=999,
            manage_guild=True,
        )

        result = EventsCog._check_event_access(
            interaction,
            self.service.get_event(self.event_id),
        )

        self.assertEqual(result, "Tato akce patří jinému Discord serveru.")

    def test_any_member_is_denied_for_missing_event(self):
        interaction = self._interaction(user_id=20, manage_guild=True)

        result = EventsCog._check_event_access(interaction, None)

        self.assertEqual(result, "Tato akce neexistuje.")


if __name__ == "__main__":
    unittest.main()
