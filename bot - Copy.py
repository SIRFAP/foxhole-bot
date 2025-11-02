import discord
from discord import app_commands
from discord.ext import commands
import json
import os

TOKEN = "MTQzMzI1NTQ5NDMxNDc1ODMzNw.G4OZfA.dMSym_6m2nBXKNH29BThxJTfC5ot7NTCFinMBg"  
ADMIN_ID = 757997281441087588  
ENTITIES_FILE = "entities.json"
KILLS_FILE = "kills.json"

# Load entity list
if os.path.exists(ENTITIES_FILE):
    with open(ENTITIES_FILE, "r", encoding="utf-8") as f:
        entities = json.load(f)
else:
    entities = []

# Load or initialize kills
if os.path.exists(KILLS_FILE):
    with open(KILLS_FILE, "r", encoding="utf-8") as f:
        kills_data = json.load(f)
else:
    kills_data = {}

def save_kills(data):
    with open(KILLS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def is_valid_entity(name):
    return any(name.lower() == e.lower() for e in entities)

intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"✅ Synced {len(synced)} commands")
    except Exception as e:
        print(f"⚠️ Sync failed: {e}")
    print(f"✅ Logged in as {bot.user}")

async def entity_autocomplete(interaction: discord.Interaction, current: str):
    return [
        app_commands.Choice(name=e, value=e)
        for e in entities if current.lower() in e.lower()
    ][:25]

@bot.tree.command(name="kill", description="Add multiple kills in one go.")
@app_commands.describe(
    entity1="First entity", number1="Number of kills for first entity",
    entity2="Second entity", number2="Number of kills for second entity",
    entity3="Third entity", number3="Number of kills for third entity",
    entity4="Fourth entity", number4="Number of kills for fourth entity",
    entity5="Fifth entity", number5="Number of kills for fifth entity",
)
@app_commands.autocomplete(
    entity1=entity_autocomplete,
    entity2=entity_autocomplete,
    entity3=entity_autocomplete,
    entity4=entity_autocomplete,
    entity5=entity_autocomplete,
)
async def kill(
    interaction: discord.Interaction,
    entity1: str = None, number1: int = 0,
    entity2: str = None, number2: int = 0,
    entity3: str = None, number3: int = 0,
    entity4: str = None, number4: int = 0,
    entity5: str = None, number5: int = 0,
):
    user_id = str(interaction.user.id)
    username = interaction.user.display_name

    if user_id not in kills_data:
        kills_data[user_id] = {}

    added_kills = []
    for entity, number in [
        (entity1, number1),
        (entity2, number2),
        (entity3, number3),
        (entity4, number4),
        (entity5, number5),
    ]:
        if entity and number > 0:
            if not is_valid_entity(entity):
                continue
            kills_data[user_id][entity] = kills_data[user_id].get(entity, 0) + number
            added_kills.append((entity, number))

    if not added_kills:
        await interaction.response.send_message("❌ No valid kills added.", ephemeral=True)
        return

    save_kills(kills_data)

    parts = [f"**{n} {e}(s)**" for e, n in added_kills]
    if len(parts) == 1:
        kills_str = parts[0]
    elif len(parts) == 2:
        kills_str = f"{parts[0]} and {parts[1]}"
    else:
        kills_str = ", ".join(parts[:-1]) + f", and {parts[-1]}"

    msg = f"💥 **{username}** has killed {kills_str}!"
    await interaction.response.send_message(msg, ephemeral=False)

@bot.tree.command(name="listprivate", description="Show your kills privately.")
async def listprivate(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    if user_id not in kills_data or not kills_data[user_id]:
        await interaction.response.send_message("You have no recorded kills.", ephemeral=True)
        return

    lines = [f"- {entity}: {count}" for entity, count in kills_data[user_id].items()]
    msg = "**Your kills:**\n" + "\n".join(lines)
    await interaction.response.send_message(msg, ephemeral=True)

@bot.tree.command(name="listpublic", description="Show your kills publicly.")
async def listpublic(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    username = interaction.user.display_name
    if user_id not in kills_data or not kills_data[user_id]:
        await interaction.response.send_message(f"{username} has no recorded kills.", ephemeral=False)
        return

    lines = [f"- {entity}: {count}" for entity, count in kills_data[user_id].items()]
    msg = f"**{username}'s kills:**\n" + "\n".join(lines)
    await interaction.response.send_message(msg, ephemeral=False)

@bot.tree.command(name="listall", description="Show total kills from all players.")
async def listall(interaction: discord.Interaction):
    if not kills_data:
        await interaction.response.send_message("No kills have been recorded yet.", ephemeral=False)
        return

    total = {}
    for user_kills in kills_data.values():
        for entity, count in user_kills.items():
            total[entity] = total.get(entity, 0) + count

    lines = [f"- {entity}: {count}" for entity, count in total.items()]
    msg = "**Total kills by everyone:**\n" + "\n".join(lines)
    await interaction.response.send_message(msg, ephemeral=False)

@bot.tree.command(name="resetmylist", description="Reset your own kills.")
async def resetmylist(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    if user_id in kills_data:
        kills_data[user_id] = {}
        save_kills(kills_data)
        await interaction.response.send_message("✅ Your kills have been reset.", ephemeral=True)
    else:
        await interaction.response.send_message("You had no kills to reset.", ephemeral=True)

@bot.tree.command(name="resetall", description="Admin only: reset all kills.")
async def resetall(interaction: discord.Interaction):
    if interaction.user.id != ADMIN_ID:
        await interaction.response.send_message("❌ You don’t have permission for this.", ephemeral=True)
        return
    kills_data.clear()
    save_kills(kills_data)
    await interaction.response.send_message("🧹 All kills have been reset!", ephemeral=False)

# ---- HELP COMMAND ----
@bot.tree.command(name="help", description="Show all available commands and how to use them.")
async def help_command(interaction: discord.Interaction):
    help_text = (
        "**🪖 Foxhole Kill Tracker Commands**\n\n"
        "• `/kill` → Add up to 5 kills in one go.\n"
        "   Example: `/kill entity1=Spatha number1=2 entity2=Falchion number2=1`\n\n"
        "• `/listprivate` → Show your total kills privately.\n"
        "• `/listpublic` → Show your total kills publicly.\n"
        "• `/listall` → Show total kills of all players.\n"
        "• `/resetmylist` → Reset only your kills.\n"
        "• `/resetall` → (Admin only) Reset all recorded kills.\n"
        "• `/help` → Show this help message.\n"
    )
    await interaction.response.send_message(help_text, ephemeral=True)

bot.run(TOKEN)
