import discord
from discord.ext import commands
from discord import app_commands
import yt_dlp
import asyncio

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix=".", intents=intents)

# YTDL setup
ytdl_format_options = {
    'format': 'bestaudio/best',
    'quiet': True
}
ffmpeg_options = {
    'options': '-vn'
}

ytdl = yt_dlp.YoutubeDL(ytdl_format_options)

class YTDLSource(discord.PCMVolumeTransformer):
    def __init__(self, source, *, data):
        super().__init__(source, volume=0.5)
        self.data = data
        self.title = data.get("title")

    @classmethod
    async def from_url(cls, url, *, loop=None):
        loop = loop or asyncio.get_event_loop()
        data = await loop.run_in_executor(None, lambda: ytdl.extract_info(url, download=False))
        
        if 'entries' in data:
            data = data['entries'][0]

        filename = data['url']
        return cls(discord.FFmpegPCMAudio(filename, **ffmpeg_options), data=data)

# 🔹 Slash Command
@bot.tree.command(name="play", description="Play a song in your VC")
@app_commands.describe(song="Enter song name or URL")
async def play_slash(interaction: discord.Interaction, song: str):
    if not interaction.user.voice:
        await interaction.response.send_message("Join a voice channel first!", ephemeral=True)
        return

    channel = interaction.user.voice.channel
    vc = interaction.guild.voice_client

    if not vc:
        vc = await channel.connect()
    else:
        await vc.move_to(channel)

    await interaction.response.send_message(f"🎶 Playing: {song}")

    player = await YTDLSource.from_url(song)
    vc.stop()
    vc.play(player)

# 🔹 Prefix Command
@bot.command(name="play")
async def play_prefix(ctx, *, song: str):
    if not ctx.author.voice:
        await ctx.send("Join a voice channel first!")
        return

    channel = ctx.author.voice.channel
    vc = ctx.voice_client

    if not vc:
        vc = await channel.connect()
    else:
        await vc.move_to(channel)

    await ctx.send(f"🎶 Playing: {song}")

    player = await YTDLSource.from_url(song)
    vc.stop()
    vc.play(player)

# Sync slash commands
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")

bot.run("YOUR_BOT_TOKEN")