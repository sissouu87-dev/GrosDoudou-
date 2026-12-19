import os
import random
from pathlib import Path

import discord
from discord import app_commands

from database import Database


ROOT = Path(__file__).resolve().parent
MASCOT_PATH = ROOT / "assets" / "grosdoudou.png"
NOURISH_IMAGE_PATH = ROOT / "assets" / "grosdoudou-nourrir.jpeg"
DATABASE_PATH = os.getenv("DATABASE_PATH", str(ROOT / "data" / "grosdoudou.sqlite3"))

BOT = discord.Client(intents=discord.Intents.default())
COMMANDS = app_commands.CommandTree(BOT)
DATABASE = Database(DATABASE_PATH)


def _mascot_embed(
    title: str, description: str, image_filename: str = "grosdoudou.png"
) -> discord.Embed:
    embed = discord.Embed(title=title, description=description, color=0xE8A6C8)
    embed.set_image(url=f"attachment://{image_filename}")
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


@COMMANDS.command(
    name="nourrir", description="Nourris GrosDoudou ou fais-le croquer un membre."
)
@app_commands.guild_only()
@app_commands.describe(
    nourriture="Quel bon petit plat GrosDoudou va-t-il manger ?",
    membre="La victime consentante du faux croc de GrosDoudou !",
)
async def nourish(
    interaction: discord.Interaction,
    nourriture: app_commands.Range[str, 1, 50] | None = None,
    membre: discord.Member | None = None,
) -> None:
    if (nourriture is None) == (membre is None):
        await interaction.response.send_message(
            "Choisis **une seule** option : une nourriture ou un membre à croquer !",
            ephemeral=True,
        )
        return

    if nourriture is not None:
        if not nourriture.strip():
            await interaction.response.send_message(
                "La nourriture ne peut pas être vide.", ephemeral=True
            )
            return
        food = discord.utils.escape_mentions(
            discord.utils.escape_markdown(nourriture.strip())
        )
        hunger_gained, xp_gained = DATABASE.nourish(
            interaction.user.id, food=nourriture
        )
        description = (
            f"GrosDoudou engloutit **{food}** en trois bouchées… "
            "il en a jusque sur les oreilles ! 🧸"
        )
    else:
        assert membre is not None
        member_name = discord.utils.escape_mentions(
            discord.utils.escape_markdown(membre.display_name)
        )
        hunger_gained, xp_gained = DATABASE.nourish(
            interaction.user.id,
            member_id=membre.id,
            member_name=membre.display_name,
        )
        description = (
            f"GrosDoudou fait semblant de croquer **{member_name}**… "
            "POUF ! La personne réapparaît aussitôt, parfaitement indemne. "
            "GrosDoudou, lui, rote un petit nuage de confettis ! 🎉"
        )

    await interaction.response.send_message(
        embed=_mascot_embed(
            "Miam !",
            description + f"\n\n**+{hunger_gained} faim · +{xp_gained} XP**",
            image_filename="grosdoudou-nourrir.jpeg",
        ),
        file=discord.File(NOURISH_IMAGE_PATH, filename="grosdoudou-nourrir.jpeg"),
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
        f"Smashs : **{stats['smashes']}**\n"
        f"Faim : **{stats['hunger']}** · XP : **{stats['xp']}**",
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


@COMMANDS.command(name="competeurkg", description="Affiche le poids de GrosDoudou.")
async def kg_counter(interaction: discord.Interaction) -> None:
    kg = f"{DATABASE.get_weight():.2f}".replace(".", ",")
    await interaction.response.send_message(
        f"⚖️ GrosDoudou pèse actuellement **{kg} kg**. Nourris-le avec `/nourrir` !"
    )


@COMMANDS.command(name="aide", description="Affiche les commandes de GrosDoudou.")
async def help_command(interaction: discord.Interaction) -> None:
    await interaction.response.send_message(
        "**Commandes GrosDoudou**\n"
        "`/smash` défi · `/hug` câlin · `/pet` caresse · `/nourrir` repas ou faux croc\n"
        "`/mascotte` image · `/competeurkg` son poids · "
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
    if not NOURISH_IMAGE_PATH.is_file():
        raise FileNotFoundError(
            f"Image pour /nourrir introuvable : {NOURISH_IMAGE_PATH}"
        )
    BOT.run(token)


if __name__ == "__main__":
    main()
