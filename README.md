# 🐾 ReedBot: The VNM Alliance Overlord (Server 2712)

Welcome to the digital brain of **VNM Alliance**. ReedBot is here to ensure you never miss a Bear Trap again and to provide AI-powered wisdom when the furnace gets too cold. He’s the only member of the alliance who doesn’t ask for speed-ups or complain about troop losses.

---

## 🛠 Features

* **Groq AI Brain:** Located in whatever designated channel your admins set up (via `/set-chatbot-channel`). Ask him for tactical advice or why your Chief looks like he hasn't slept in three years.
* **The "Don't Forget" Suite:** Automated nagging for **Bear Trap** and **Arena** events. 
* **Command Center:** Management via slash commands and a very organized `bot_data/config.json`.
* **Environmentally Friendly:** Runs on `.env` variables because hardcoding tokens is a sin against the Coding Gods.

---

## 🏗 Requirements

ReedBot requires Python 3.11 or higher. He refuses to run on "vintage" software.

```bash
pip install -r requirements.txt
```

**The Shopping List:**
* `discord.py>=2.5.3` (The spine)
* `python-dotenv>=1.1.1` (The secret keeper)
* `aiohttp>=3.12.0` (The Groq provider network client)

---

## 🗝 Setup (The Secret Sauce)

Create a `.env` file in the root directory. If you leak your token, that’s between you and the hackers—don't blame the bot.

```ini
DISCORD_TOKEN=your_bot_token
DISCORD_APPLICATION_ID=your_app_id
GROQ_API_KEY=your_groq_key
```

---

## 📂 The Anatomy of Reed

* `app.py`: The morning coffee. It wakes the beast.
* `cogs/chatbot.py`: The AI logic. Any claims of sentience are strictly rumors.
* `cogs/notification.py`: The nagging engine. Reminds you to fight 10-30 mins before you're late.
* `cogs/config.py`: The control panel for the power-hungry.
* `bot_data/config.json`: Where the bot stores its "memories."

---

## 🎮 How to Boss Reed Around

### For the "Chosen Ones" (Admins):
| Command | Action |
| :--- | :--- |
| `/set-bear-trap-1` | Schedule the first bear (`DD/MM/YYYY HH:MM`) |
| `/set-bear-trap-2` | Schedule the second bear (`DD/MM/YYYY HH:MM`) |
| `/set-arena-reminder`| Schedule your daily beating (`DD/MM/YYYY HH:MM`) |
| `/set-bear-channel` | Tell Reed where to scream bear trap reminders |
| `/set-arena-channel` | Tell Reed where to scream arena reminders |
| `/set-chatbot-channel` | Assign the AI to a specific channel |
| `/set-bot-name` | Dynamically rename the bot |

Just go to your server's designated AI channel and speak your mind. He’s surprisingly polite for a bunch of code.

---

## 📝 Technical Gossip

* **Punctuality:** Reed pokes you **10 minutes** before Bear Trap and **30 minutes** before Arena. No more "I was washing my hair" excuses.
* **The Silent Treatment:** If the AI hits a `429 RESOURCE_EXHAUSTED` error, it will simply ignore you until it feels better. Don't take it personally.
* **Cleanliness:** Code comments and logs have been scrubbed for production. It’s leaner than a Level 1 Infantryman.

> **Note:** ReedBot cannot actually generate Fire Crystals. Please stop asking. He's as broke as the rest of us.