import os
import unittest
from unittest.mock import patch

import bot


class BotTests(unittest.TestCase):
    def test_registers_eight_slash_commands(self) -> None:
        names = {command.name for command in bot.COMMANDS.get_commands()}

        self.assertEqual(
            names,
            {
                "smash",
                "hug",
                "pet",
                "nourrir",
                "mascotte",
                "profil",
                "classement",
                "aide",
            },
        )

    def test_nourrir_has_optional_food_and_server_member_options(self) -> None:
        command = bot.COMMANDS.get_command("nourrir")
        self.assertIsNotNone(command)
        schema = command.to_dict(bot.COMMANDS)

        self.assertFalse(schema["dm_permission"])
        self.assertEqual(
            [(option["name"], option["type"], option["required"]) for option in schema["options"]],
            [("nourriture", 3, False), ("membre", 6, False)],
        )

    def test_requires_token_from_environment(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "DISCORD_TOKEN"):
                bot.main()

    def test_mascot_asset_exists(self) -> None:
        self.assertTrue(bot.MASCOT_PATH.is_file())

    def test_nourish_asset_exists(self) -> None:
        self.assertTrue(bot.NOURISH_IMAGE_PATH.is_file())


if __name__ == "__main__":
    unittest.main()
