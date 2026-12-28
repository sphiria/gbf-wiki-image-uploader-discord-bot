import os
import unittest
from unittest.mock import AsyncMock, Mock, patch

import discord
import images

with patch.dict(os.environ, DISCORD_TOKEN="test", GUILD_ID="1"), patch.object(discord.Client, "run"):
    import main


class UploadTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.interaction = Mock()
        self.interaction.user = Mock(spec=discord.Member, id=42, roles=[])
        self.interaction.user.guild.owner_id = 42
        self.interaction.response.send_message = AsyncMock()
        self.enterContext(patch.object(main, "last_used", {}))
        self.enterContext(patch.object(main, "DRY_RUN", False))
        self.enterContext(patch.object(main, "get_persistent_response_message", AsyncMock()))
        self.edit = self.enterContext(patch.object(main, "edit_public_message", AsyncMock()))
        self.worker = self.enterContext(patch.object(main, "WikiImages")).return_value
        self.page = self.worker.wiki.pages["Vira"]

    async def test_suggestions(self):
        suggest = main.upload_page_type_autocomplete
        choices = await suggest(self.interaction, "")
        self.assertEqual(len(choices), 25)
        self.assertEqual([c.value for c in choices[:4]], [
            "character", "character_fs_skin", "character_animation", "weapon"
        ])
        self.assertEqual(len(set(main.PAGE_TYPES)), 26)
        for value in main.PAGE_TYPES:
            matches = await suggest(self.interaction, value.upper())
            self.assertIn(value, [c.value for c in matches])
        matches = await suggest(self.interaction, "PROFILE (STICK")
        self.assertEqual([c.value for c in matches], ["profile_stickers"])

    async def test_invalid_type_before_cooldown(self):
        await main.upload.callback(self.interaction, "character_full", "Vira")
        self.assertIn("Unknown page type", self.interaction.response.send_message.await_args.args[0])
        self.assertFalse(main.last_used)
        self.interaction.response.send_message.assert_awaited_once()
        self.worker.check_character_full.assert_not_called()

    async def test_animation_summary(self):
        self.worker.check_character_animations.return_value = {
            "sheets_uploaded": 2, "sheets_existing": 3, "sheets_planned": 0,
            "scripts_uploaded": 1, "scripts_existing": 4, "scripts_planned": 0,
            "manifest": "uploaded",
        }
        await main.upload.callback(self.interaction, "character_animation", "Vira")
        self.worker.check_character_animations.assert_called_once_with(self.page)
        self.worker.check_character.assert_not_called()
        summary = self.edit.await_args.args[1]
        self.assertIn("Sheets: 2 uploaded, 3 existing, 0 planned", summary)
        self.assertIn("Scripts: 1 uploaded, 4 existing, 0 planned", summary)
        self.assertIn("Manifest: uploaded", summary)
        self.assertNotIn("Images", summary)
        self.assertNotIn("Total URLs", summary)

    async def test_static_summary(self):
        await main.upload.callback(self.interaction, "character", "Vira")
        self.worker.check_character.assert_called_once_with(self.page)
        self.worker.check_character_animations.assert_not_called()
        summary = self.edit.await_args.args[1]
        self.assertIn("Images downloaded:", summary)
        self.assertNotIn("Animations:", summary)

    def test_cli(self):
        with patch.object(images, "WikiImages", return_value=self.worker), patch(
            "sys.argv", ["images.py", "character_animation", "Vira"]
        ):
            images.main()
        self.worker.ensure_proxy_ready.assert_called_once()
        self.worker.check_character_animations.assert_called_once_with(self.page)
        self.worker.check_character.assert_not_called()
