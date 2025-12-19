import os
import discord
from discord.ext import commands
from discord.ui import View, Select

# --------------------
# Bot Setup
# --------------------
intents = discord.Intents.default()
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

TICKET_CATEGORY_NAME = "Tickets"
LOG_CHANNEL_NAME = "ticket-logs"
SESSION_CHANNEL_ID = 1448591930735988837  # channel to send sessions to

# --------------------
# Ticket Dropdown
# --------------------
class TicketSelect(Select):
    def __init__(self):
        options = [
            discord.SelectOption(
                label="Support Tickets",
                description="Partnerships, questions, bugs or issues",
                emoji="🎫"
            ),
            discord.SelectOption(
                label="Middle Leadership Team",
                description="HOY, SENCO, timetable, student reports",
                emoji="📘"
            ),
            discord.SelectOption(
                label="Senior Leadership Team",
                description="Safeguarding, appeals, staff reports",
                emoji="📕"
            ),
        ]

        super().__init__(
            placeholder="Select a ticket category...",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        guild = interaction.guild
        user = interaction.user

        category = discord.utils.get(guild.categories, name=TICKET_CATEGORY_NAME)
        if not category:
            category = await guild.create_category(TICKET_CATEGORY_NAME)

        channel = await guild.create_text_channel(
            name=f"ticket-{user.name}",
            category=category
        )

        await channel.set_permissions(guild.default_role, view_channel=False)
        await channel.set_permissions(user, view_channel=True, send_messages=True)

        log_channel = discord.utils.get(guild.text_channels, name=LOG_CHANNEL_NAME)
        if log_channel:
            await log_channel.send(
                f"📩 **New Ticket Opened**\n"
                f"User: {user.mention}\n"
                f"Category: **{self.values[0]}**"
            )

        await interaction.response.send_message(
            f"✅ Your ticket has been created: {channel.mention}",
            ephemeral=True
        )

        await channel.send(
            f"Hello {user.mention},\n\n"
            f"Thank you for opening a **{self.values[0]}** ticket.\n"
            "A member of the relevant team will assist you shortly."
        )

class TicketView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())

# --------------------
# Ticket Panel Command
# --------------------
@bot.tree.command(name="ticketpanel", description="Send the ticket panel")
async def ticketpanel(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🎟️ Support Tickets",
        description=(
            "**By opening a support ticket you will be able to speak to a member of our dedicated support team**\n\n"
            "**Support tickets are to be opened for:**\n"
            "• Partnerships\n"
            "• Normal Questions\n"
            "• Bugs or Issues\n\n"
            "Please understand all of our tickets are logged to a Discord channel.\n\n"
            "**Middle Leadership Team**\n"
            "• Report on a Student\n"
            "• Questions for your Head Of Year\n"
            "• Issues with your timetable\n"
            "• Requesting SENCO\n\n"
            "**Senior Leadership Team**\n"
            "• Report on another server\n"
            "• Ban Appeal\n"
            "• Safeguarding issues\n"
            "• Report on a Staff member\n"
            "• Partnership Requests\n"
            "• Partnership updates"
        ),
        color=discord.Color.blue()
    )

    await interaction.response.send_message(embed=embed, view=TicketView())

# --------------------
# Sessions Command (NEW)
# --------------------
@bot.tree.command(name="sessions", description="Send a session announcement to the sessions channel")
async def sessions(interaction: discord.Interaction):
    channel = bot.get_channel(SESSION_CHANNEL_ID)

    if channel is None:
        await interaction.response.send_message(
            "❌ Session channel not found.", ephemeral=True
        )
        return

    embed = discord.Embed(
        title="📢 Session Announcement - 19/12/2025",
        description=(
            "A member of the Senior Leadership will be hosting a session, "
            "you can find the details below.\n\n"
            "**Date:** 19/12/2025\n"
            f"**Host:** {interaction.user.name}\n"
            "**Start:** 19:00 GMT/BST\n\n"
            "Please react below accordingly to indicate your attendance status.\n\n"
            "**Kind Regards,**\n"
            f"{interaction.user.mention}\n"
            "*Senior Leadership Team*"
        ),
        color=discord.Color.green()
    )

    message = await channel.send(
        content="@everyone",
        embed=embed,
        allowed_mentions=discord.AllowedMentions(everyone=True)
    )

    await message.add_reaction("✅")
    await message.add_reaction("❌")
    await message.add_reaction("❓")

    await interaction.response.send_message(
        "✅ Session announcement sent.", ephemeral=True
    )

# --------------------
# Bot Ready
# --------------------
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"✅ Logged in as {bot.user}")

# --------------------
# Run Bot (Railway)
# --------------------
bot.run(os.getenv("MTQ1MTY3Nzg1NzEyNTM2NzgxOA.Gj01mO.h5mdUzItfhjTj1OTNkBkbS1syQ48xRKFKzGTdE"))
