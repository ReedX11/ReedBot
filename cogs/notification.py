import discord
from discord.ext import commands, tasks
from discord import app_commands
import datetime
from datetime import timezone
from .config import ConfigStore
from typing import List


class Notifications(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.config_store = ConfigStore()
        self.notifier_task.start()
        self.notification_channel_id = None
        self.notification_channel_id = None

    @tasks.loop(minutes=1.0)
    async def notifier_task(self):

        if (
            self.config_store.get_config("notifications_enabled", "true").lower()
            != "true"
        ):
            return

        now_utc = datetime.datetime.now(timezone.utc)

        stored_bear_id = self.config_store.get_config("bear_channel_id")
        bear_id = int(stored_bear_id) if stored_bear_id else None
        bear_trap_channel = self.bot.get_channel(bear_id) if bear_id else None

        if bear_trap_channel:
            if self.should_run_bear_trap_1_task(now_utc):
                embed = discord.Embed(
                    description=(
                        "@everyone\n\n"
                        "📢 Bear Trap 1 in 10 minutes ! 😎\n\n"
                        "Don't forget to use Pet Skills !\n\n"
                        "Good luck ✨"
                    )
                )
                embed.set_image(
                    url="https://images-ext-1.discordapp.net/external/XVBhO9UqSVh8PFIoXrByIvil1leuuBve-7R3bsrihgE/https/whiteoutdata.com/wp-content/uploads/2024/05/bear-hunting-guide-whiteout-survival-300x172.webp"
                )
                await bear_trap_channel.send(embed=embed)

            if self.should_run_bear_trap_2_task(now_utc):
                embed = discord.Embed(
                    description=(
                        "@everyone\n\n"
                        "📢 Bear Trap 2 in 10 minutes ! 😎\n\n"
                        "Don't forget to use Pet Skills !\n\n"
                        "Good luck ✨"
                    )
                )
                embed.set_image(
                    url="https://images-ext-1.discordapp.net/external/XVBhO9UqSVh8PFIoXrByIvil1leuuBve-7R3bsrihgE/https/whiteoutdata.com/wp-content/uploads/2024/05/bear-hunting-guide-whiteout-survival-300x172.webp"
                )
                await bear_trap_channel.send(embed=embed)

        stored_arena_id = self.config_store.get_config("arena_channel_id")
        arena_id = int(stored_arena_id) if stored_arena_id else None
        reminder_channel = self.bot.get_channel(arena_id) if arena_id else None
        if reminder_channel:
            if self.should_run_arena_reminder_task(now_utc):
                embed = discord.Embed(
                    description=(
                        "@everyone\n\n"
                        "Arena\n\n"
                        "!!! ARENA REMINDER !!!\n\n"
                        "⚔️ 30 MINUTES UNTIL ARENA RESET ⚔️\n\n"
                    )
                )
                embed.set_image(
                    url="https://images-ext-1.discordapp.net/external/tR_8NkL-okMWj0nx_f5ijKqDqY8q1NGKz2RsDdI9izQ/https/gom-s3-user-avatar.s3.us-west-2.amazonaws.com/wp-content/uploads/2023/04/%25E7%25AB%259E%25E6%258A%2580%25E5%259C%25BA.png"
                )
                await reminder_channel.send(embed=embed)

    @notifier_task.before_loop
    async def before_notifier_task(self):
        await self.bot.wait_until_ready()

    @notifier_task.error
    async def notifier_task_error(self, error):
        import traceback

        traceback.print_exc()

    def cog_unload(self):
        self.notifier_task.cancel()

    async def custom_condition_check(self):
        return False

    async def send_notification(self, message):
        if not self.notification_channel_id:
            for guild in self.bot.guilds:
                for channel in guild.text_channels:
                    if channel.permissions_for(guild.me).send_messages:
                        self.notification_channel_id = channel.id
                        break
                if self.notification_channel_id:
                    break

        if self.notification_channel_id:
            channel = self.bot.get_channel(self.notification_channel_id)
            if channel:
                await channel.send(message)

        self.notification_channel_id = ctx.channel.id
        await ctx.send(f"This channel has been set as the notification channel!")

    async def datetime_autocomplete(
        self, interaction: discord.Interaction, current: str
    ) -> List[app_commands.Choice[str]]:
        curr_date = datetime.datetime.now(datetime.timezone.utc).strftime("%d/%m/%Y")
        suggestions = [
            f"{curr_date} 12:00",
            f"{curr_date} 14:00",
            f"{curr_date} 15:00",
            f"{curr_date} 16:00",
            f"{curr_date} 17:00",
            f"{curr_date} 18:00",
            f"{curr_date} 19:00",
        ]
        return [
            app_commands.Choice(name=suggestion, value=suggestion)
            for suggestion in suggestions
            if current.lower() in suggestion.lower()
        ][:25]

    @app_commands.command(
        name="set-bear-trap-1", description="Set the time for Bear Trap 1 notifications"
    )
    @app_commands.describe(value="Date and time in format DD/MM/YYYY HH:MM")
    @app_commands.autocomplete(value=datetime_autocomplete)
    async def set_bear_trap_1_slash(self, interaction: discord.Interaction, value: str):
        if not self.config_store.get_config("bear_channel_id"):
            await interaction.response.send_message(
                "❌ You must set the bear trap channel first using `/set-bear-channel`!",
                ephemeral=True,
            )
            return

        try:
            dt = datetime.datetime.strptime(value, "%d/%m/%Y %H:%M")
            self.config_store.set_config("bear_trap_1", value)
            await interaction.response.send_message(
                f"✅ Bear trap 1 has been set with value: {value}", ephemeral=True
            )
        except (ValueError, TypeError):
            await interaction.response.send_message(
                "❌ Invalid format! Please use DD/MM/YYYY HH:mm (e.g., 23/08/2025 13:00)",
                ephemeral=True,
            )

    @app_commands.command(
        name="set-bear-trap-2", description="Set the time for Bear Trap 2 notifications"
    )
    @app_commands.describe(value="Date and time in format DD/MM/YYYY HH:MM")
    @app_commands.autocomplete(value=datetime_autocomplete)
    async def set_bear_trap_2_slash(self, interaction: discord.Interaction, value: str):
        if not self.config_store.get_config("bear_channel_id"):
            await interaction.response.send_message(
                "❌ You must set the bear trap channel first using `/set-bear-channel`!",
                ephemeral=True,
            )
            return

        try:
            dt = datetime.datetime.strptime(value, "%d/%m/%Y %H:%M")
            self.config_store.set_config("bear_trap_2", value)
            await interaction.response.send_message(
                f"✅ Bear trap 2 has been set with value: {value}", ephemeral=True
            )
        except (ValueError, TypeError):
            await interaction.response.send_message(
                "❌ Invalid format! Please use DD/MM/YYYY HH:mm (e.g., 23/08/2025 13:00)",
                ephemeral=True,
            )

    @app_commands.command(
        name="set-arena-reminder",
        description="Set the time for Arena reminder notifications",
    )
    @app_commands.describe(value="Date and time in format DD/MM/YYYY HH:MM")
    @app_commands.autocomplete(value=datetime_autocomplete)
    async def set_arena_reminder_slash(
        self, interaction: discord.Interaction, value: str
    ):
        if not self.config_store.get_config("arena_channel_id"):
            await interaction.response.send_message(
                "❌ You must set the arena channel first using `/set-arena-channel`!",
                ephemeral=True,
            )
            return

        try:
            dt = datetime.datetime.strptime(value, "%d/%m/%Y %H:%M")
            self.config_store.set_config("arena_reminder", value)
            await interaction.response.send_message(
                f"✅ Arena reminder has been set with value: {value}", ephemeral=True
            )
        except (ValueError, TypeError):
            await interaction.response.send_message(
                "❌ Invalid format! Please use DD/MM/YYYY HH:mm (e.g., 23/08/2025 13:00)",
                ephemeral=True,
            )

    @app_commands.command(
        name="toggle-notifications", description="Enable or disable all notifications"
    )
    @app_commands.describe(enable="True to enable, False to disable notifications")
    async def toggle_notifications_slash(
        self, interaction: discord.Interaction, enable: bool
    ):
        self.config_store.set_config("notifications_enabled", str(enable))
        status = "enabled" if enable else "disabled"
        await interaction.response.send_message(
            f"✅ Notifications have been {status}.", ephemeral=True
        )

    @app_commands.command(
        name="set-bear-channel",
        description="Set the channel for Bear Trap notifications",
    )
    @app_commands.describe(channel="The channel for bear notifications")
    async def set_bear_channel_slash(
        self, interaction: discord.Interaction, channel: discord.TextChannel
    ):
        self.config_store.set_config("bear_channel_id", str(channel.id))
        await interaction.response.send_message(
            f"✅ Bear trap channel has been set to: {channel.mention}", ephemeral=True
        )

    @app_commands.command(
        name="set-arena-channel",
        description="Set the channel for Arena Reminder notifications",
    )
    @app_commands.describe(channel="The channel for arena notifications")
    async def set_arena_channel_slash(
        self, interaction: discord.Interaction, channel: discord.TextChannel
    ):
        self.config_store.set_config("arena_channel_id", str(channel.id))
        await interaction.response.send_message(
            f"✅ Arena reminder channel has been set to: {channel.mention}",
            ephemeral=True,
        )

    def should_run_bear_trap_1_task(self, now_utc: datetime.datetime) -> bool:
        time_str = self.config_store.get_config("bear_trap_1", "23/08/2025 19:00")
        try:
            dt = datetime.datetime.strptime(time_str, "%d/%m/%Y %H:%M")
            scheduled_date = dt.date()
            hour = dt.hour
            minute = dt.minute
        except Exception:
            scheduled_date = now_utc.date()
            hour, minute = 19, 0

        if minute > 10:
            minute -= 10
        else:
            minute += 50
            hour -= 1
        days_since = (now_utc.date() - scheduled_date).days
        is_alternate_day = days_since == 0 or days_since % 2 == 0
        if is_alternate_day and now_utc.hour == hour and now_utc.minute == minute:
            return True
        return False

    def should_run_bear_trap_2_task(self, now_utc: datetime.datetime) -> bool:
        time_str = self.config_store.get_config("bear_trap_2", "23/08/2025 13:00")
        try:
            dt = datetime.datetime.strptime(time_str, "%d/%m/%Y %H:%M")
            scheduled_date = dt.date()
            hour = dt.hour
            minute = dt.minute
        except Exception:
            scheduled_date = now_utc.date()
            hour, minute = 13, 0

        if minute > 10:
            minute -= 10
        else:
            minute += 50
            hour -= 1

        days_since = (now_utc.date() - scheduled_date).days
        is_alternate_day = days_since == 0 or days_since % 2 == 0

        if is_alternate_day and now_utc.hour == hour and now_utc.minute == minute:
            return True
        return False

    def should_run_arena_reminder_task(self, now_utc: datetime.datetime) -> bool:
        time_str = self.config_store.get_config("arena_reminder", "23/08/2025 23:30")
        try:
            dt = datetime.datetime.strptime(time_str, "%d/%m/%Y %H:%M")
            scheduled_dt = datetime.datetime(
                dt.year, dt.month, dt.day, dt.hour, dt.minute, tzinfo=timezone.utc
            )
        except Exception:
            scheduled_dt = datetime.datetime(
                now_utc.year, now_utc.month, now_utc.day, 23, 30, tzinfo=timezone.utc
            )

        reminder_dt = scheduled_dt - datetime.timedelta(minutes=30)

        if (
            now_utc.year == reminder_dt.year
            and now_utc.month == reminder_dt.month
            and now_utc.day == reminder_dt.day
            and now_utc.hour == reminder_dt.hour
            and now_utc.minute == reminder_dt.minute
        ):
            return True
        return False

    async def cog_command_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.send(
                "You don't have permission to use this command. Administrator permission is required."
            )
        elif isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"Missing required argument: {error.param.name}")
            if ctx.command.help:
                await ctx.send(f"Usage: {ctx.command.help}")
        else:
            await ctx.send(f"An error occurred: {str(error)}")


async def setup(bot):
    cog = Notifications(bot)
    await bot.add_cog(cog)
