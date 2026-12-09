# 📩 DM Ticket Bot

A Discord DM-based ticket support bot built with **Python** and **discord.py**.

DM Ticket Bot allows users to contact server staff through the bot's DMs. It automatically creates private ticket channels and forwards messages between users and staff.

## ✨ Features

- **DM Ticket System** — Create support tickets through Discord DMs.
- **Automatic Ticket Channels** — Automatically creates private channels for inquiries.
- **Ticket Verification Codes** — Generate unique codes to connect users with the support system.
- **Code Expiration** — Verification codes expire after 5 minutes.
- **Cooldown System** — Prevents users from generating codes too frequently.
- **Message Forwarding** — Forwards messages between users and staff.
- **Attachment Support** — Supports forwarding files and attachments.
- **Custom Emoji Reactions** — Reacts to successfully forwarded messages.
- **SQLite Database** — Stores server settings, verification codes, and active tickets.
- **Slash Commands** — Easy configuration through Discord slash commands.
- **Persistent UI** — Uses Discord Components V2 for the ticket panel.

## 🛠️ Requirements

- Python 3.10+
- discord.py 2.x
- SQLite3

## 📦 Installation

1. Clone this repository.

```bash
git clone https://github.com/YOUR_USERNAME/DM-Ticket-Bot.git
cd DM-Ticket-Bot
```

2. Install dependencies.

```bash
pip install -U discord.py
```

3. Configure your bot token in `config.py`.

```python
token = "YOUR_BOT_TOKEN"
```

4. Start the bot.

```bash
python main.py
```

## ⚙️ Slash Commands

| Command | Description | Permission |
|---|---|---|
| `/자동화` | Creates the ticket panel | Administrator |
| `/카테고리설정` | Sets the ticket channel category | Administrator |
| `/이모지설정` | Sets the forwarding reaction emoji | Administrator |
| `/문의종료` | Closes the current ticket | Ticket channel |

## 📖 How It Works

1. An administrator configures the ticket category.
2. The administrator runs `/자동화` to create the ticket panel.
3. A user clicks the code generation button.
4. The user receives a unique verification code.
5. The user sends the code to the bot's DM.
6. The bot creates a private ticket channel.
7. Messages and attachments are forwarded between the user and staff.
8. Staff can close the ticket using `/문의종료`.

## 📁 Project Structure

```text
DM-Ticket-Bot/
├── main.py
├── config.py
├── database.db
└── README.md
```

## 🔒 Security

- Never share your Discord bot token.
- Do not upload your real `config.py` containing your bot token.
- Add `config.py` and `database.db` to `.gitignore` before publishing.
- Use a secure bot permission configuration.

## 📜 License & Credits

Originally created by **xzkrv**.

- Modified version: 2nd revision
- Free distribution
- Reselling is prohibited.

---

**DM Ticket Bot** — Simple and efficient Discord DM support management.
