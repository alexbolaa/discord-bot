import discord
from discord.ext import commands, tasks
import os
from discord import app_commands
import requests
import time

# Ottieni il token dal secret environment
TOKEN = os.getenv('TOKEN')

# Se il token è mancante, lancia un errore
if TOKEN is None:
    raise ValueError("Errore: il token del bot non è stato trovato. Assicurati di averlo aggiunto nei secrets di Replit.")

# Impostazioni degli intents necessari
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

# Crea il bot con un prefisso di comando (in questo caso "!")
bot = commands.Bot(command_prefix="!", intents=intents)

# =====================================================
# 🗣️ Slash Command /annuncio (crea un annuncio per il server)
# =====================================================
@bot.tree.command(name="annuncio", description="Crea un annuncio per il server")
async def annuncio(interaction: discord.Interaction, titolo: str, contenuto: str, colore: str = "blue", ping: bool = False):
    # Colori personalizzati
    COLORS = {
        "blue": discord.Color.blue(),
        "green": discord.Color.green(),
        "red": discord.Color.red(),
        "yellow": discord.Color.gold(),
        "purple": discord.Color.purple(),
        "orange": discord.Color.orange(),
    }

    # Verifica se il colore scelto è valido
    if colore not in COLORS:
        colore = "blue"  # Imposta un colore di default se non è valido

    # Crea l'embed per l'annuncio
    embed = discord.Embed(title=titolo, description=contenuto, color=COLORS[colore])
    embed.set_footer(text=f"Annuncio creato da {interaction.user.name}", icon_url=interaction.user.avatar.url)

    # Se `ping` è True, ping l'utente, altrimenti no
    if ping:
        await interaction.response.send_message(f"{interaction.user.mention}", embed=embed)
    else:
        await interaction.response.send_message(embed=embed)

# =====================================================
# Esegui il bot con il token
# =====================================================
@bot.event
async def on_ready():
    # Forza la sincronizzazione immediata dei comandi slash
    await bot.tree.sync()  
    print(f"Bot {bot.user} connesso e pronto!")

    # Avvia il ciclo di ping ogni 5 minuti dopo che il bot è pronto
    keep_alive.start()

# ============================================
# Funzione keep-alive per Uptime Robot
# ============================================
@tasks.loop(seconds=300)  # Esegui ogni 5 minuti (300 secondi)
async def keep_alive():
    print("Ping al bot per mantenerlo attivo!")
    await bot.change_presence(activity=discord.Game(name="Pingato da Uptime Robot"))

    # Invia un HTTP ping al tuo Uptime Robot monitor
    try:
        response = requests.get("https://api.uptimerobot.com/v2/getMonitors", headers={
            "Content-Type": "application/x-www-form-urlencoded",
            "Authorization": "Bearer <YOUR_UPTIME_ROBOT_API_KEY>"
        })
        if response.status_code == 200:
            print("Ping effettuato con successo")
        else:
            print(f"Errore nel ping: {response.status_code}")
    except Exception as e:
        print(f"Errore nella richiesta HTTP: {e}")

# Esegui il bot Discord
bot.run(TOKEN)
