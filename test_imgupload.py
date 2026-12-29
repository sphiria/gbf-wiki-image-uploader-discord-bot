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
            "sheets_uploaded": 2, "sheets_updated": 5, "sheets_existing": 3, "sheets_planned": 0,
            "scripts_uploaded": 1, "scripts_updated": 6, "scripts_existing": 4, "scripts_planned": 0,
            "manifest": "uploaded",
        }
        await main.upload.callback(self.interaction, "character_animation", "Vira")
        self.worker.check_character_animations.assert_called_once_with(self.page)
        self.worker.check_character.assert_not_called()
        summary = self.edit.await_args.args[1]
        self.assertIn("Sheets: 2 uploaded, 5 updated, 3 existing, 0 planned", summary)
        self.assertIn("Scripts: 1 uploaded, 6 updated, 4 existing, 0 planned", summary)
        self.assertIn("Manifest: uploaded", summary)
        self.assertNotIn("Images", summary)
        self.assertNotIn("Total URLs", summary)

    async def test_animation_failure_before_and_after_expiry(self):
        self.interaction.followup.send = AsyncMock()
        self.worker.check_character_animations.side_effect = ValueError("Missing sheet")
        for elapsed in (30, 1500):
            with self.subTest(elapsed=elapsed), patch.object(main, "time") as clock:
                main.last_used.clear()
                self.edit.reset_mock()
                clock.time.side_effect = [100, 100, 100 + elapsed]
                await main.upload.callback(self.interaction, "character_animation", "Vira")
                self.edit.assert_awaited_once()
                self.assertEqual(
                    self.edit.await_args.args[1],
                    f"Upload failed for `Vira` (character_animation) in {elapsed}s!"
                    "\n\n**Animations:**"
                    "\n\u2022 Sheets: 0 uploaded, 0 updated, 0 existing"
                    "\n\u2022 Scripts: 0 uploaded, 0 updated, 0 existing"
                    "\n\u2022 Manifest: not published"
                    "\n\nError details:\n```\nError: Missing sheet\n```",
                )
                self.interaction.followup.send.assert_not_called()

    async def test_partial_animation_failure(self):
        def fail_after_progress(page):
            self.worker._status_callback(
                "animation_uploading",
                animation={"sheets_uploaded": 3, "sheets_updated": 2, "sheets_existing": 15},
            )
            raise ValueError("Spritesheet update did not succeed: Npc ab 3040086000_01.png")

        self.worker.check_character_animations.side_effect = fail_after_progress
        await main.upload.callback(self.interaction, "character_animation", "Forte")
        self.edit.assert_awaited_once()
        summary = self.edit.await_args.args[1]
        self.assertIn("Sheets: 3 uploaded, 2 updated, 15 existing", summary)
        self.assertIn("Scripts: 0 uploaded, 0 updated, 0 existing", summary)
        self.assertIn("Manifest: not published", summary)
        self.assertIn("Error: Spritesheet update did not succeed: Npc ab 3040086000_01.png", summary)
        self.assertNotIn("planned", summary)

    async def test_static_failure_has_no_animation_counts(self):
        self.worker.check_character.side_effect = ValueError("Static failure")
        await main.upload.callback(self.interaction, "character", "Vira")
        summary = self.edit.await_args.args[1]
        self.assertIn("Error: Static failure", summary)
        self.assertNotIn("Animations:", summary)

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


class PublicFailureTests(unittest.IsolatedAsyncioTestCase):
    async def test_empty_stderr_only_edits_summary(self):
        msg = AsyncMock()
        await main.report_public_failure(msg, "Upload failed", " \n")
        msg.edit.assert_awaited_once_with(content="Upload failed")

    async def test_expired_interaction_uses_channel_message(self):
        expired = discord.HTTPException(
            Mock(status=401, reason="Unauthorized"),
            {"code": 50027, "message": "Invalid Webhook Token"},
        )
        msg = AsyncMock(id=123)
        msg.edit.side_effect = expired
        refreshed = msg.channel.fetch_message.return_value
        await main.report_public_failure(msg, "Upload failed", "x" * 501)
        msg.channel.fetch_message.assert_awaited_once_with(123)
        refreshed.edit.assert_awaited_once_with(
            content="Upload failed\n\nError details:\n```\n" + "x" * 500 + "\n```"
        )

    async def test_reporting_failure_preserves_worker_error_in_logs(self):
        msg = AsyncMock()
        msg.edit.side_effect = OSError("Discord unavailable")
        with self.assertLogs("main", level="ERROR") as logs:
            await main.report_public_failure(msg, "Upload failed", "Missing sheet")
        self.assertIn("Missing sheet", logs.output[0])
        msg.edit.assert_awaited_once()
