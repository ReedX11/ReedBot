import discord
from discord.ext import commands
import os
import asyncio
from dotenv import load_dotenv

load_dotenv()


class ReedBot:
    def __init__(self, command_prefix="!"):
        self.intents = discord.Intents.default()
        self.intents.message_content = True

        app_id_str = os.getenv("DISCORD_APPLICATION_ID")
        application_id = None
        if app_id_str:
            try:
                application_id = int(app_id_str)
            except ValueError:
                application_id = None

        if application_id is not None:
            self.bot = commands.Bot(
                command_prefix=command_prefix,
                intents=self.intents,
                application_id=application_id,
            )
        else:
            self.bot = commands.Bot(command_prefix=command_prefix, intents=self.intents)

    async def load_cogs(self):

        print("Loading cogs...")
        for filename in ["config.py", "notification.py", "chatbot.py"]:
            try:
                await self.bot.load_extension(f"cogs.{filename[:-3]}")
                print(f"Loaded cog: {filename[:-3]}")
            except Exception as e:
                print(f"Failed to load cog {filename[:-3]}: {e}")

    async def setup(self):
        await self.load_cogs()

        @self.bot.event
        async def on_ready():
            print(f"Logged in as {self.bot.user.name}")
            print(f"Bot ID: {self.bot.user.id}")
            try:
                await self.bot.tree.sync()
                print("Application commands synced.")
            except Exception as e:
                print(f"Failed to sync application commands: {e}")
            print("------")

        @self.bot.event
        async def on_message(message):
            print(
                f"[Main Debug] Received global message from {message.author}: {message.content[:50]}"
            )
            await self.bot.process_commands(message)

    def run(self):
        async def runner():
            await self.setup()
            await self.bot.start(os.getenv("DISCORD_TOKEN"))

        asyncio.run(runner())


if __name__ == "__main__":
    bot = ReedBot()
    bot.run()
