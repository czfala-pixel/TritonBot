from __future__ import annotations

import asyncio
import unittest
from unittest import mock
from unittest.mock import AsyncMock

import discord

from views.command_panel_view import (
    CreateEventModal,
    EventPaginationView,
    CommandPanelView,
    GuideSelectView,
    replace_panel_message,
)
from views.event_view import EventView


class CommandPanelTests(unittest.TestCase):
    def test_replace_panel_message_deletes_old_message_before_sending(self):
        message = mock.Mock()
        message.delete = AsyncMock()
        interaction = mock.Mock(message=message)
        interaction.response.send_message = AsyncMock()

        asyncio.run(replace_panel_message(interaction, content="Nové menu"))

        message.delete.assert_awaited_once_with()
        interaction.response.send_message.assert_awaited_once_with(content="Nové menu")

    def test_panel_is_persistent_and_has_expected_buttons(self):
        view = CommandPanelView()

        self.assertIsNone(view.timeout)
        self.assertEqual(len(view.children), 5)
        self.assertEqual(
            [item.custom_id for item in view.children],
            [
                "panel:actions",
                "panel:events",
                "panel:personal",
                "panel:guide",
                "panel:admin",
            ],
        )

    def test_guide_select_contains_all_guide_topics(self):
        view = GuideSelectView()

        self.assertEqual(len(view.children), 1)
        select = view.children[0]
        self.assertIsInstance(select, discord.ui.Select)
        self.assertEqual(len(select.options), 11)
        self.assertEqual(select.options[0].value, "zacatek")

    def test_create_event_modal_contains_input_fields(self):
        modal = CreateEventModal()

        self.assertEqual(len(modal.children), 3)

    def test_event_pagination_splits_long_list_into_pages(self):
        events = [
            {
                "id": index,
                "title": f"Akce {index}",
                "starts_at": "2099-01-03T19:00:00+01:00",
                "capacity": 10,
                "going_count": 0,
            }
            for index in range(1, 13)
        ]
        view = EventPaginationView(events, page_size=5)

        self.assertEqual(view.page_count, 3)
        self.assertEqual(len(view.current_events()), 5)
        self.assertTrue(view.previous.disabled)
        self.assertFalse(view.next.disabled)

    def test_event_view_has_persistent_custom_ids(self):
        view = EventView(42)

        self.assertIsNone(view.timeout)
        self.assertEqual(
            [item.custom_id for item in view.children],
            ["event:42:going", "event:42:maybe", "event:42:not_going"],
        )


if __name__ == "__main__":
    unittest.main()
