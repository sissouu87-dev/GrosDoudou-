import os
import unittest
from unittest.mock import patch

import bot


class BotTests(unittest.TestCase):
    def test_registers_seven_slash_commands(self) -> None:
        names = {command.name for command in bot.COMMANDS.get_commands()}

        self.assertEqual(
            names,
            {"smash", "hug", "pet", "mascotte", "profil", "classement", "aide"},
        )

    def test_requires_token_from_environment(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(RuntimeError, "DISCORD_TOKEN"):
                bot.main()

    def test_mascot_asset_exists(self) -> None:
        self.assertTrue(bot.MASCOT_PATH.is_file())


if __name__ == "__main__":
    unittest.main()
