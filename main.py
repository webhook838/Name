import asyncio
import discord
from discord import app_commands
import yagmail

# 1. Setup Yagmail & Bot
EMAIL_ADDRESS = "gabin.mesples12@gmail.com"
APP_PASSWORD = "bzfkdrwbyrbqngmi"
import os

# Replace your hardcoded token on line 9 with:
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
yag = yagmail.SMTP(EMAIL_ADDRESS, APP_PASSWORD)


class MyBot(discord.Client):

    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()


bot = MyBot()

@bot.event
async def on_ready():
    await start_web_server()
    print(f"Logged in as {bot.user}")

@bot.tree.command(
    name="sendemail", description="Send a custom email via Discord"
)
@app_commands.allowed_installs(guilds=True, users=True)
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
async def send_email(
    interaction: discord.Interaction, to: str, subject: str, message: str
):
    await interaction.response.defer(ephemeral=True)

    try:
        # Run yag.send in a background thread so the bot doesn't freeze
        await asyncio.to_thread(
            yag.send, to=to, subject=subject, contents=[message]
        )
        await interaction.followup.send(
            f"Email sent to `{to}`!", ephemeral=True
        )
        print(f"Email has been sent by '{interaction.user.name}' to the following email address: '{to}' with:")
        print()
        print(f"Subject: '{subject}'")
        print()
        print(f"Body: '{message}'")
    except Exception as e:
        await interaction.followup.send(
            f"Error sending email: `{e}`", ephemeral=True
        )

import os
from aiohttp import web

async def health_check(request):
    return web.Response(text="Bot is alive!")

async def start_web_server():
    app = web.Application()
    app.router.add_get("/", health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.environ.get("PORT", 10000))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

bot.run(DISCORD_TOKEN)
