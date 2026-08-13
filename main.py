import discord
from discord.ext import commands
from discord.ui import View, Button, Modal, TextInput
import datetime
from collections import deque
import os

TOKEN = os.getenv("DISCORD_TOKEN") or "WKLEJ_TUTAJ_TOKEN"
intents = discord.Intents.all()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

join_times = deque()
msg_times = {}

# --- WERYFIKACJA ---

class WeryfikacjaModal(Modal, title="Weryfikacja RP"):
    imie = TextInput(label="Imię RP", placeholder="Jan", max_length=20, required=True)
    nazwisko = TextInput(label="Nazwisko RP", placeholder="Kowalski", max_length=20, required=True)
    wiek = TextInput(label="Wiek RP", placeholder="25", max_length=3, required=True)
    miasto = TextInput(label="Miasto / Diecezja RP", placeholder="Gniezno", max_length=30, required=True)
    droga = TextInput(label="wierny / ksiądz", placeholder="wierny", max_length=10, required=True)

    async def on_submit(self, interaction: discord.Interaction):
        g = interaction.guild
        if "ksi" in self.droga.value.lower():
            rola = discord.utils.get(g.roles, name="Kandydat na Księdza") or await g.create_role(name="Kandydat na Księdza", color=discord.Color.orange())
            nick = f"Kandydat {self.imie.value} {self.nazwisko.value}"
            # zgłoszenie do prymasa
            kan = discord.utils.get(g.text_channels, name="kancelaria-prymasa")
            if kan:
                await kan.send(f"👑 **Zgłoszenie do Prymasa Polski:** {interaction.user.mention} chce być księdzem jako **{self.imie.value} {self.nazwisko.value}** | Wiek RP: {self.wiek.value} | {self.miasto.value}")
            await interaction.user.add_roles(rola)
            try: await interaction.user.edit(nick=nick)
            except: pass
            await interaction.response.send_message(f"✅ Zgłoszenie trafiło do Prymasa Polski. Rola: **Kandydat na Księdza** | Nick: {nick}", ephemeral=True)
        else:
            rola = discord.utils.get(g.roles, name="Wierny") or await g.create_role(name="Wierny", color=discord.Color.green())
            nick = f"{self.imie.value} {self.nazwisko.value}"
            await interaction.user.add_roles(rola)
            try: await interaction.user.edit(nick=nick)
            except: pass
            await interaction.response.send_message(f"✅ Zweryfikowano jako **Wierny**. Nick: {nick}", ephemeral=True)

class VerifyView(View):
    def __init__(self):
        super().__init__(timeout=None)
    @discord.ui.button(label="ZWERYFIKUJ SIĘ", style=discord.ButtonStyle.green, custom_id="ver_final", emoji="✅")
    async def btn(self, interaction: discord.Interaction, button: Button):
        await interaction.response.send_modal(WeryfikacjaModal())

# --- BEZPIECZEŃSTWO ---

@bot.event
async def on_ready():
    await bot.tree.sync()
    bot.add_view(VerifyView())
    print(f"ONLINE BEZPIECZEŃSTWO+WERYFIKACJA {bot.user}")

@bot.event
async def on_member_join(member):
    now = datetime.datetime.now(datetime.timezone.utc)
    join_times.append(now)
    while join_times and (now - join_times[0]).total_seconds() > 15:
        join_times.popleft()
    if len(join_times) >= 5: # RAID 5 w 15s
        for ch in member.guild.text_channels:
            try: await ch.set_permissions(member.guild.default_role, send_messages=False)
            except: pass
        log = discord.utils.get(member.guild.text_channels, name="logi-ochrony")
        if log: await log.send(f"🚨 RAID 5 osób w 15s - LOCKDOWN. Ostatni: {member.mention}")
        join_times.clear()

@bot.event
async def on_guild_channel_delete(channel):
    async for entry in channel.guild.audit_logs(limit=1, action=discord.AuditLogAction.channel_delete):
        if (datetime.datetime.now(datetime.timezone.utc) - entry.created_at).total_seconds() < 5:
            try:
                await channel.guild.ban(entry.user, reason="ANTY-NUKE")
                await channel.guild.create_text_channel(name=entry.target.name)
                log = discord.utils.get(channel.guild.text_channels, name="logi-ochrony")
                if log: await log.send(f"🛡️ ANTY-NUKE: {entry.user.mention} zbanowany za kasowanie #{entry.target.name}. Wszystkie zgłoszenia na księdza trafiają do Prymasa Polski.")
            except: pass

@bot.event
async def on_message(message):
    if message.author.bot or not message.guild: return
    # anty spam 5 msg 5s
    now = datetime.datetime.now()
    times = msg_times.get(message.author.id, deque())
    times.append(now)
    while times and (now - times[0]).total_seconds() > 5: times.popleft()
    msg_times[message.author.id] = times
    if len(times) >= 5:
        try:
            await message.author.timeout(datetime.timedelta(minutes=10), reason="SPAM")
            await message.channel.purge(limit=5, check=lambda m: m.author == message.author)
        except: pass
        return
    await bot.process_commands(message)

@bot.tree.command(name="setup", description="Tylko weryfikacja + bezpieczeństwo")
@commands.has_permissions(administrator=True)
async def setup(interaction: discord.Interaction):
    await interaction.response.defer()
    g = interaction.guild
    wierny = discord.utils.get(g.roles, name="Wierny") or await g.create_role(name="Wierny", color=discord.Color.green())
    kandydat = discord.utils.get(g.roles, name="Kandydat na Księdza") or await g.create_role(name="Kandydat na Księdza", color=discord.Color.orange())
    prymas = discord.utils.get(g.roles, name="Prymas Polski") or await g.create_role(name="Prymas Polski", color=discord.Color.gold())

    kanal = discord.utils.get(g.text_channels, name="weryfikacja")
    if kanal:
        try: await kanal.delete()
        except: pass
    kanal = await g.create_text_channel(name="weryfikacja", overwrites={g.default_role: discord.PermissionOverwrite(view_channel=True, send_messages=False), g.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)})
    logi = discord.utils.get(g.text_channels, name="logi-ochrony") or await g.create_text_channel(name="logi-ochrony")
    kan_prymas = discord.utils.get(g.text_channels, name="kancelaria-prymasa") or await g.create_text_channel(name="kancelaria-prymasa", overwrites={g.default_role: discord.PermissionOverwrite(view_channel=False), prymas: discord.PermissionOverwrite(view_channel=True), g.me: discord.PermissionOverwrite(view_channel=True)})

    for ch in g.text_channels:
        if ch.id not in [kanal.id, logi.id, kan_prymas.id] and ch.name not in ["regulamin"]:
            try:
                await ch.set_permissions(g.default_role, view_channel=False)
                await ch.set_permissions(wierny, view_channel=True, send_messages=True)
                await ch.set_permissions(kandydat, view_channel=True, send_messages=True)
            except: pass

    embed = discord.Embed(title="✅ WERYFIKACJA", description="**@everyone widzi ten kanał**\n\nImię RP, Nazwisko RP, Wiek RP, Miasto, wierny/ksiądz\n\n**wierny** -> Wierny\n**ksiądz** -> Kandydat na Księdza (konto na kleryka)\n\n> 📩 Wszystkie zgłoszenia na księdza trafiają do Prymasa Polski na {kan_prymas.mention}\n\n**Ochrona:** Anty-Raid, Anty-Nuke, Anty-Spam działa sama.".replace("{kan_prymas.mention}", kan_prymas.mention), color=0x00FF00)
    await kanal.send(embed=embed, view=VerifyView())
    await interaction.followup.send(f"✅ Gotowe. Weryfikacja: {kanal.mention} (widzi @everyone) | Logi: {logi.mention} | Kancelaria Prymasa: {kan_prymas.mention}\nTylko bezpieczeństwo + weryfikacja. Nic więcej.", ephemeral=False)

bot.run(TOKEN)
