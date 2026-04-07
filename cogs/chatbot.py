import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_community.tools import DuckDuckGoSearchRun
import json
import urllib.request
from .config import ConfigStore


class Chatbot(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.config_store = ConfigStore()
        load_dotenv()

        self.groq_key = os.getenv("GROQ_API_KEY")
        self.groq_base = os.getenv("GROQ_API_BASE", "https://api.groq.com/openai")
        self.chat_history = {}
        self.persona = "A real human texting a friend. Use casual language and occasional slang, but maintain perfect grammar and punctuation. Avoid robotic phrasing. Be helpful, with about 30% humor and a slightly annoyed, sarcastic undertone"
        if not self.groq_key:
            print("[Chatbot] Warning: GROQ_API_KEY is not defined in .env")

    @property
    def system_prompt(self):
        bot_name = self.config_store.get_config("bot_name", "ReedBot")
        return (
            f"You are {bot_name}. You are naturally {self.persona}. "
            "Your internal knowledge is outdated. "
            "You MUST search the internet to answer ANY real-world questions, trivia, current events, or facts. "
            "To search, output exactly: #SEARCH: [your query here] "
            "Do not output anything else if you search. "
            f"If the question is just chatting, answer normally under 500 chars while maintaining your {self.persona} persona."
        )

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        print(
            f"[Core Debug] Rcvd message in #{getattr(message.channel, 'name', 'unknown')} from {message.author}: {message.content}"
        )

        chatbot_channel_id = self.config_store.get_config("chatbot_channel_id")
        is_valid_channel = False
        if chatbot_channel_id:
            if str(message.channel.id) == str(chatbot_channel_id):
                is_valid_channel = True

        if message.author.bot or not is_valid_channel:
            print("[Core Debug] Return early 1 (bot or wrong channel)")
            return

        if not self.groq_key:
            print("[Core Debug] Return early 2 (no API key)")
            await message.reply("Groq API key is not configured. Set GROQ_API_KEY.")
            return

        user_text = message.content.strip()
        if not user_text:
            print("[Core Debug] Return early 3 (empty text)")
            return

        print("[Core Debug] Initializing memory structure")
        channel_id = str(message.channel.id)
        if channel_id not in self.chat_history:
            self.chat_history[channel_id] = [
                {"role": "system", "content": self.system_prompt}
            ]
        else:
            self.chat_history[channel_id][0] = {
                "role": "system",
                "content": self.system_prompt,
            }

        print("[Core Debug] Appending user message")
        self.chat_history[channel_id].append(
            {
                "role": "user",
                "content": f"{message.author.display_name} says: {user_text}",
            }
        )
        if len(self.chat_history[channel_id]) > 40:
            self.chat_history[channel_id] = [
                self.chat_history[channel_id][0]
            ] + self.chat_history[channel_id][-39:]

        print("[Core Debug] Entering typing context manager")
        async with message.channel.typing():
            print("[Core Debug] Inside typing context manager!")
            try:
                llm = ChatGroq(
                    api_key=self.groq_key,
                    model_name="llama-3.3-70b-versatile",
                    temperature=0.8,
                    max_tokens=1000,
                )

                search_tool = DuckDuckGoSearchRun()

                print(
                    f"[Chatbot Debug] Sending prompt to llm, chat history length: {len(self.chat_history[channel_id])}"
                )
                response = await llm.ainvoke(self.chat_history[channel_id])
                content = response.content
                print(f"[Chatbot Debug] LLM first response: {content}")

                if content and "#SEARCH:" in content:
                    query = content.split("#SEARCH:")[1].strip()
                    print(f'[Chatbot Debug] Detected #SEARCH tag. Query: "{query}"')
                    try:
                        search_result = search_tool.invoke(query)
                        print(
                            f"[Chatbot Debug] DuckDuckGo results retrieved (length: {len(search_result)})"
                        )

                        # Add date fallback from web if it seems related
                        if any(
                            k in query.lower()
                            for k in ["date", "time", "today", "current", "now"]
                        ):
                            try:
                                req = urllib.request.Request(
                                    "https://timeapi.io/api/Time/current/zone?timeZone=UTC",
                                    headers={"User-Agent": "Mozilla/5.0"},
                                )
                                with urllib.request.urlopen(req, timeout=5) as url:
                                    data = json.loads(url.read().decode())
                                    time_api_result = f"\n\nSystem Note: The current date and time from the web API is {data['dateTime']}."
                                    search_result += time_api_result
                            except Exception as api_e:
                                print(f"[Chatbot Debug] Date API failed: {api_e}")

                    except Exception as e:
                        print(f"[Chatbot Debug] DuckDuckGo extraction failed: {e}")
                        search_result = "Search failed."

                    temp_history = self.chat_history[channel_id].copy()
                    temp_history.append({"role": "assistant", "content": content})
                    temp_history.append(
                        {
                            "role": "user",
                            "content": f"Context: {search_result}\n\nAnswer the user's previous question directly using this context. Act as if you natively knew this information. Maintain your {self.persona} persona! Do NOT mention searches, search results, or context. Do NOT use the #SEARCH command again.",
                        }
                    )

                    print(f"[Chatbot Debug] Sending context to llm for second pass")
                    final_response = await llm.ainvoke(temp_history)
                    content = final_response.content
                    print(f"[Chatbot Debug] LLM final response length: {len(content)}")
                    if "#SEARCH:" in content:
                        content = content.split("#SEARCH:")[0].strip()

                if not content:
                    return

                if len(content) > 2000:
                    chunks = [
                        content[i : i + 2000] for i in range(0, len(content), 2000)
                    ]
                    for chunk in chunks:
                        await message.reply(chunk)
                else:
                    await message.reply(content)

                self.chat_history[channel_id].append(
                    {"role": "assistant", "content": content}
                )

            except Exception as e:
                print(f"[Chatbot] API error: {e}")
                await message.reply(f"Sorry, I encountered an error: {e}")

    @app_commands.command(
        name="setpersona", description="Change the persona for the bot"
    )
    @app_commands.default_permissions(administrator=True)
    async def set_persona(self, interaction: discord.Interaction, persona: str):
        self.persona = persona
        self.chat_history.clear()
        await interaction.response.send_message(
            f"✅ Persona updated! New persona:\n```\n{persona}\n```", ephemeral=True
        )

    @app_commands.command(
        name="set-chatbot-channel",
        description="Set the designated channel for the chatbot",
    )
    @app_commands.describe(channel="The channel for the chatbot")
    @app_commands.default_permissions(administrator=True)
    async def set_chatbot_channel_slash(
        self, interaction: discord.Interaction, channel: discord.TextChannel
    ):
        self.config_store.set_config("chatbot_channel_id", str(channel.id))
        await interaction.response.send_message(
            f"✅ Chatbot channel has been updated to {channel.mention}!", ephemeral=True
        )

    @app_commands.command(
        name="set-bot-name",
        description="Set the name that the AI bot uses to identify itself",
    )
    @app_commands.describe(name="The new name for the bot")
    @app_commands.default_permissions(administrator=True)
    async def set_bot_name_slash(self, interaction: discord.Interaction, name: str):
        self.config_store.set_config("bot_name", name)
        self.chat_history.clear()
        await interaction.response.send_message(
            f"✅ The bot name has been updated to **{name}**!", ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Chatbot(bot))
