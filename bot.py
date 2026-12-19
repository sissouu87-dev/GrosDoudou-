import os
import random
from pathlib import Path

import discord
from discord import app_commands

from database import Database


ROOT = Path(__file__).resolve().parent
MASCOT_PATH = ROOT / "assets" / "grosdoudou.png"
DATABASE_PATH = os.getenv("DATABASE_PATH", str(ROOT / "data" / "grosdoudou.sqlite3"))

BOT = discord.Client(intents=discord.Intents.default())
COMMANDS = app_commands.CommandTree(BOT)
DATABASE = Database(DATABASE_PATH)


def _mascot_embed(title: str, description: str) -> discord.Embed:
    embed = discord.Embed(title=title, description=description, color=0xE8A6C8)
    embed.set_image(url="attachment://grosdoudou.png")
    return embed


@COMMANDS.command(name="smash", description="Défie GrosDoudou dans un match amical !")
async def smash(interaction: discord.Interaction) -> None:
    outcome = random.choice(
        [
            "GrosDoudou esquive avec un roulé-boulé !",
            "GrosDoudou gagne grâce à son câlin-éclair !",
            "Égalité ! Vous finissez tous les deux dans un tas de coussins.",
        ]
    )
    DATABASE.record(interaction.user.id, "smashes")
    await interaction.response.send_message(
        f"🥊 {interaction.user.mention} défie GrosDoudou… {outcome}"
    )


@COMMANDS.command(name="hug", description="Offre un câlin à GrosDoudou.")
async def hug(interaction: discord.Interaction) -> None:
    DATABASE.record(interaction.user.id, "hugs")
    await interaction.response.send_message(
        f"🧸 {interaction.user.mention} reçoit un énorme câlin de GrosDoudou !"
    )


@COMMANDS.command(name="pet", description="Fais une caresse à GrosDoudou.")
async def pet(interaction: discord.Interaction) -> None:
    DATABASE.record(interaction.user.id, "pets")
    await interaction.response.send_message(
        f"🐾 {interaction.user.mention} gratouille GrosDoudou derrière l’oreille. Il ronronne !"
    )


@COMMANDS.command(name="mascotte", description="Affiche la mascotte GrosDoudou.")
async def mascot(interaction: discord.Interaction) -> None:
    await interaction.response.send_message(
        embed=_mascot_embed("Voici GrosDoudou !", "La mascotte officielle du serveur 🧸"),
        file=discord.File(MASCOT_PATH, filename="grosdoudou.png"),
    )


@COMMANDS.command(name="profil", description="Consulte tes interactions avec GrosDoudou.")
async def profile(interaction: discord.Interaction) -> None:
    stats = DATABASE.get_stats(interaction.user.id)
    await interaction.response.send_message(
        f"🧸 **Profil de {interaction.user.display_name}**\n"
        f"Câlins : **{stats['hugs']}** · Caresses : **{stats['pets']}** · "
        f"Smashs : **{stats['smashes']}**",
        ephemeral=True,
    )


@COMMANDS.command(name="classement", description="Affiche les plus grands amis de GrosDoudou.")
async def leaderboard(interaction: discord.Interaction) -> None:
    rows = DATABASE.get_leaderboard()
    if not rows:
        await interaction.response.send_message(
            "Le classement est vide pour le moment. Va faire un câlin avec `/hug` !",
            ephemeral=True,
        )
        return

    lines = [
        f"**{position}.** <@{user_id}> — {affection} câlin(s) et caresse(s)"
        for position, (user_id, affection) in enumerate(rows, start=1)
    ]
    await interaction.response.send_message(
        "🏆 **Les amis de GrosDoudou**\n" + "\n".join(lines)
    )


@COMMANDS.command(name="aide", description="Affiche les commandes de GrosDoudou.")
async def help_command(interaction: discord.Interaction) -> None:
    await interaction.response.send_message(
        "**Commandes GrosDoudou**\n"
        "`/smash` défi amical · `/hug` câlin · `/pet` caresse · `/mascotte` image\n"
        "`/profil` tes stats · `/classement` les meilleurs amis · `/aide` cette aide",
        ephemeral=True,
    )


@BOT.event
async def on_ready() -> None:
    await COMMANDS.sync()
    print(f"Connecté en tant que {BOT.user}")


def main() -> None:
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise RuntimeError("La variable d’environnement DISCORD_TOKEN est obligatoire.")
    if not MASCOT_PATH.is_file():
        raise FileNotFoundError(f"Image de mascotte introuvable : {MASCOT_PATH}")
    BOT.run(token)


if __name__ == "__main__":
    main()
