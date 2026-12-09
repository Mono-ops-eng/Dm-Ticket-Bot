### by. xzkrv 2차 수정, 무료배포, 리셀 금지

import discord
from discord.ext import commands
from discord import app_commands
import sqlite3
import random
import string
import asyncio
import time
import config

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

def db():
    return sqlite3.connect("database.db")

def init_db():
    with db() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            guild_id INTEGER PRIMARY KEY,
            user_id INTEGER,
            category_id INTEGER,
            emoji TEXT
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS codes (
            code TEXT PRIMARY KEY,
            user_id INTEGER,
            guild_id INTEGER,
            created_at INTEGER
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            channel_id INTEGER PRIMARY KEY,
            user_id INTEGER,
            guild_id INTEGER
        )
        """)

@bot.event
async def on_ready():
    await bot.tree.sync()
    bot.add_view(SupportView())
    print(f"login: {bot.user}")
    print(f"https://discord.com/oauth2/authorize?client_id={bot.user.id}&permissions=8&scope=bot")
    await bot.change_presence(activity=discord.Game(name=f"{len(bot.guilds)}개의 서버에서 일 하는 중"))

# 컨테이너 만드는 함수
def ui(title, desc):
    view = discord.ui.LayoutView()

    container = discord.ui.Container(
        discord.ui.TextDisplay(title),
        discord.ui.Separator(),
        discord.ui.TextDisplay(desc),
        accent_color=0xFFFFFF
    )

    view.add_item(container)
    return view

def make_code():
    return "xzkrv-" + "".join(random.choices(string.ascii_lowercase + string.digits, k=6))

@bot.tree.command(name="카테고리설정", description="DM 문의 채널이 생성될 카테고리를 설정합니다.")
@app_commands.checks.has_permissions(administrator=True)
async def set_category(inter: discord.Interaction, 카테고리: discord.CategoryChannel):

    with db() as conn:
        conn.execute("""
        INSERT OR REPLACE INTO settings (guild_id, category_id)
        VALUES (?, ?)
        """, (inter.guild.id, 카테고리.id))

    await inter.response.send_message(
        view=ui("### 🗂️ 저장 완료", "카테고리가 설정되었습니다."),
        ephemeral=True
    )

    

@bot.tree.command(name="이모지설정", description="DM 문의가 성공했을때 반응할 이모지를 설정합니다.")
@app_commands.checks.has_permissions(administrator=True)
async def set_emoji(inter: discord.Interaction, 이모지: str):

    try:
        msg = await inter.channel.send("test")
        await msg.add_reaction(이모지)
        await msg.delete()
    except:
        return await inter.response.send_message(
            view=ui("### ❌ 오류", "올바른 이모지가 아닙니다."),
            ephemeral=True
        )

    with db() as conn:
        conn.execute("""
        INSERT INTO settings (guild_id, emoji)
        VALUES (?, ?)
        ON CONFLICT(guild_id)
        DO UPDATE SET emoji=excluded.emoji
        """, (inter.guild.id, 이모지))

    await inter.response.send_message(
        view=ui("### 🗂️ 저장 완료", f"이모지가 설정되었습니다.\n-# **앞으로 메시지 전달에 성공하면 메시지에 `{이모지}`를 반응합니다.**"),
        ephemeral=True
    )

def has_ticket(user_id, guild_id):
    with db() as conn:
        data = conn.execute(
            "SELECT * FROM tickets WHERE user_id=? AND guild_id=?",
            (user_id, guild_id)
        ).fetchone()
    return data is not None

# 버튼 처리
class CodeButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="코드 발급하기", custom_id="create_code")

    async def callback(self, interaction: discord.Interaction):
        now = int(time.time())

        if has_ticket(interaction.user.id, interaction.guild.id):
            return await interaction.response.send_message(
                view=ui("### ❌ 오류", "이미 문의가 진행중입니다."),
                ephemeral=True
            )

        with db() as conn:
            data = conn.execute("""
                SELECT created_at FROM codes
                WHERE guild_id=? AND user_id=?
                ORDER BY created_at DESC
                LIMIT 1
            """, (interaction.guild.id, interaction.user.id)).fetchone()

        if data:
            last_time = data[0]

            if now - last_time < 120:
                return await interaction.response.send_message(
                    view=ui(
                        "### ⏳ 잠시만요",
                        f"{120 - (now - last_time)}초 후 다시 발급 가능합니다."
                    ),
                    ephemeral=True
                )
            
        code = make_code()

        with db() as conn:
            conn.execute("""
                INSERT INTO codes (code, user_id, guild_id, created_at)
                VALUES (?, ?, ?, ?)
                """, (code, interaction.user.id, interaction.guild.id, int(time.time())))

        await interaction.response.send_message(
            view=ui("### 🎟 코드 발급", f"`{code}`\n(5분 유효)\n-# **이 코드를 봇의 개인 DM으로 보내주세요.**"),
            ephemeral=True
        )

class SupportView(discord.ui.LayoutView):
    def __init__(self):
        super().__init__(timeout=None)

        self.add_item(
            discord.ui.Container(
                discord.ui.TextDisplay("### 📩 DM 문의 코드 발급"),
                discord.ui.Separator(),
                discord.ui.TextDisplay("버튼을 눌러 코드를 생성하세요"),
                discord.ui.Separator(),

                discord.ui.Section(
                    discord.ui.TextDisplay("> **오른쪽 버튼을 눌러 코드를 발급하세요.**"),
                    accessory=CodeButton()
                ),

                accent_color=0xFFFFFF
            )
        )

@bot.tree.command(name="자동화", description="DM 문의할때 필요한 코드 발급을 자동화 합니다.")
@app_commands.checks.has_permissions(administrator=True)
async def auto(inter: discord.Interaction):
    await inter.response.send_message(view=SupportView())

# 중요한거임 이거 dm 문의 처리임
@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    if isinstance(message.channel, discord.DMChannel):

        with db() as conn:
            data = conn.execute("SELECT guild_id, created_at FROM codes WHERE code=?",
                                (message.content,)).fetchone()

        if data:
            guild_id, created = data

            if has_ticket(message.author.id, guild_id):
                return await message.channel.send(view=ui("### ❌ 오류", "이미 문의가 진행중입니다."))

            if time.time() - created > 300:
                return await message.channel.send(
                    view=ui("### ❌ 만료", "코드가 만료되었거나 없는 코드입니다.")
                )

            guild = bot.get_guild(guild_id)

            with db() as conn:
                cat = conn.execute("SELECT category_id FROM settings WHERE guild_id=?",
                                   (guild_id,)).fetchone()

            if not cat:
                return await message.channel.send(
                    view=ui("### ❌ 오류", "서버 설정이 되어있지 않습니다.\n서버 관리자에게 문의하세요.")
                )

            category = guild.get_channel(cat[0])

            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False),
                message.author: discord.PermissionOverwrite(view_channel=True, send_messages=True),
                guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)
            }

            for role in guild.roles:
                if role.permissions.administrator:
                    overwrites[role] = discord.PermissionOverwrite(view_channel=True, send_messages=True)

            channel = await guild.create_text_channel(
                name=f"dm-{message.author.name}",
                category=category,
                overwrites=overwrites
            )

            with db() as conn:
                conn.execute("INSERT INTO tickets VALUES (?, ?, ?)",
                             (channel.id, message.author.id, guild_id))
                conn.execute("DELETE FROM codes WHERE code=?", (message.content,))

            await channel.send(
                view=ui("### 🔗 문의 시작", f"{message.author.mention} 님 문의")
            )

            await message.channel.send(
                view=ui("### 🔗 연결 완료", "문의가 생성되었습니다.")
            )
            return

        with db() as conn:
            ticket = conn.execute("SELECT channel_id FROM tickets WHERE user_id=?",
                                  (message.author.id,)).fetchone()

        if ticket:
            channel = bot.get_channel(ticket[0])

            files = [await att.to_file() for att in message.attachments]

            embed = discord.Embed(
                description=message.content,
                color=0xFFFFFF
            )
            embed.set_footer(
                text=message.author.display_name,
                icon_url=message.author.display_avatar.url
            )

            await channel.send(embed=embed, files=files)

            with db() as conn:
                emoji = conn.execute(
                    "SELECT emoji FROM settings WHERE guild_id=?",
                    (channel.guild.id,)
                ).fetchone()

            if emoji and emoji[0]:
                await message.add_reaction(emoji[0])

        return

    with db() as conn:
        ticket = conn.execute("SELECT user_id, guild_id FROM tickets WHERE channel_id=?",
                              (message.channel.id,)).fetchone()

    if ticket:
        user_id, guild_id = ticket
        user = await bot.fetch_user(user_id)

        files = [await att.to_file() for att in message.attachments]

        embed = discord.Embed(description=message.content)
        embed.set_footer(
            text=message.author.display_name,
            icon_url=message.author.display_avatar.url
        )

        await user.send(embed=embed, files=files)

        with db() as conn:
            emoji = conn.execute("SELECT emoji FROM settings WHERE guild_id=?",
                                 (guild_id,)).fetchone()

        if emoji and emoji[0]:
            await message.add_reaction(emoji[0])

    await bot.process_commands(message)

@bot.tree.command(name="문의종료", description="현재 문의를 종료합니다.")
async def close(inter: discord.Interaction):

    with db() as conn:
        ticket = conn.execute("SELECT user_id FROM tickets WHERE channel_id=?",
                              (inter.channel.id,)).fetchone()

    if not ticket:
        return await inter.response.send_message(
            view=ui("### ❌ 오류", "문의 채널이 아닙니다."),
            ephemeral=True
        )

    user = await bot.fetch_user(ticket[0])

    await user.send(view=ui("### 📩 문의 종료", "문의가 종료되었습니다."))

    await inter.response.send_message(
        view=ui("### ⏳ 종료 중", "3초 후 채널 삭제")
    )

    await asyncio.sleep(3)

    with db() as conn:
        conn.execute("DELETE FROM tickets WHERE channel_id=?", (inter.channel.id,))

    await inter.channel.delete()

##### 건드리지 마세요 #####

init_db() 
bot.run(config.token)

##### 건드리지 마세요 #####
