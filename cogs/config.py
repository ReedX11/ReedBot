import os
import json


class ConfigStore:
    def __init__(self, filename="config.json"):
        base_dir = os.path.dirname(os.path.dirname(__file__))
        data_dir = os.path.join(base_dir, "bot_data")
        os.makedirs(data_dir, exist_ok=True)
        self.filepath = os.path.join(data_dir, filename)
        if not os.path.exists(self.filepath):
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump({}, f)

    def set_config(self, key, value):
        config = self._read_config()
        config[key] = value
        self._write_config(config)

    def get_config(self, key, default=None):
        config = self._read_config()
        return config.get(key, default)

    def get_all_config(self):
        return self._read_config()

    def delete_config(self, key):
        config = self._read_config()
        if key in config:
            del config[key]
            self._write_config(config)
            return True
        return False

    def _read_config(self):
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, "r", encoding="utf-8") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return {}
        return {}

    def _write_config(self, config):
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)


class Properties(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.store = ConfigStore()

    @commands.command(name="getconfig")
    @commands.is_owner()
    async def get_config(self, ctx, key: str = None):
        if key is None:
            all_config = self.store.get_all_config()
            if not all_config:
                await ctx.send("No configuration values stored.")
                return

            config_list = "\n".join([f"**{k}**: {v}" for k, v in all_config.items()])
            await ctx.send(f"**Configuration:**\n{config_list}")
        else:
            value = self.store.get_config(key)
            if value is None:
                await ctx.send(f"Configuration key `{key}` not found.")
            else:
                await ctx.send(f"**{key}**: {value}")

    @commands.command(name="setconfig")
    @commands.is_owner()
    async def set_config(self, ctx, key: str, *, value: str):
        self.store.set_config(key, value)
        await ctx.send(f"✅ Configuration `{key}` set to: `{value}`")

    @commands.command(name="delconfig")
    @commands.is_owner()
    async def delete_config(self, ctx, key: str):
        if self.store.delete_config(key):
            await ctx.send(f"✅ Configuration key `{key}` deleted.")
        else:
            await ctx.send(f"❌ Configuration key `{key}` not found.")


async def setup(bot):
    await bot.add_cog(Properties(bot))
