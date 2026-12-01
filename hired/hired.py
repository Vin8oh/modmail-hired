
import discord
from discord.ext import commands

from core import checks
from core.models import PermissionLevel


# ==========================================
# CONFIGURATION
# ==========================================

ANNOUNCEMENT_CHANNEL_ID = 1509542429504700628
STAFF_LOG_CHANNEL_ID = 1509335510487797890


# ==========================================
# DEPARTMENT CONFIGURATION
# ==========================================

DEPARTMENTS = {
    "executive team": {
        "aliases": [
            "executives",
            "executive",
            "exec",
            "ex"
        ],
        "message": (
            "{user} hired as Executive Team, please view:\n"
            "<#1509538968969023698>\n"
            "<#1509538903634350150>\n"
            "<#1509654458638799060>"
        )
    },

    "management": {
        "aliases": [
            "management",
            "mgmt"
        ],
        "message": (
            "{user} hired as Management , please view:\n"
            "<#1509538968969023698>\n"
            "<#1509682818886795305>\n"
            "<#1509538903634350150>"
        )
    },

    "team leads": {
        "aliases": [
            "team leads",
            "team leaders",
            "team lead",
            "team leader",
            "tl"
        ],
        "message": (
            "{user} hired as Team Leads, please view:\n"
            "<#1510068229320478770>\n"
            "<#1509538968969023698>\n"
            "<#1509538903634350150>"
        )
    },

    "human resource": {
        "aliases": [
            "human resource",
            "human resources",
            "hr"
        ],
        "message": (
            "{user} hired as Human Resource, please view:\n"
            "<#1509538968969023698>\n"
            "<#1509538968969023698>\n"
            "<#1509662235474001920>"
        )
    },

    "moderator": {
        "aliases": [
            "moderator",
            "moderators",
            "mod",
            "mods"
        ],
        "message": (
            "{user} hired as Moderator, please view:\n"
            "<#1509656707356426280>\n"
            "<#1509538968969023698>\n"
            "<#1509538903634350150>"
        )
    }
}


# ==========================================
# PLUGIN
# ==========================================

class Hired(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    # --------------------------------------
    # DEPARTMENT RESOLVER
    # --------------------------------------

    def get_department(self, department):

        department = department.strip().casefold()

        for name, data in DEPARTMENTS.items():

            if department == name.casefold():
                return name, data

            for alias in data["aliases"]:

                if department == alias.casefold():
                    return name, data

        return None, None

    # --------------------------------------
    # CHANNEL RESOLVER
    # --------------------------------------

    async def get_channel(self, channel_id):

        if not channel_id:
            return None

        channel = self.bot.get_channel(channel_id)

        if channel is None:
            try:
                channel = await self.bot.fetch_channel(channel_id)
            except discord.HTTPException:
                return None

        return channel

    # --------------------------------------
    # HIRED COMMAND
    # --------------------------------------

    @commands.command(
        name="hired",
        description="Announce that a member has been hired."
    )
    @commands.guild_only()
    @checks.has_permissions(PermissionLevel.MODERATOR)
    async def hired(
        self,
        ctx,
        member: discord.Member,
        *,
        department: str
    ):

        # Resolve department

        department_name, department_data = self.get_department(
            department
        )

        if department_data is None:

            available = (
                "Executive Team\n"
                "Management\n"
                "Team Leads (TL)\n"
                "Human Resource (HR)\n"
                "Moderator (Mod)"
            )

            return await ctx.send(
                "Invalid department.\n\n"
                "**Available departments:**\n"
                f"{available}"
            )

        # Resolve announcement channel

        announcement_channel = await self.get_channel(
            ANNOUNCEMENT_CHANNEL_ID
        )

        if announcement_channel is None:

            return await ctx.send(
                "The announcement channel is not configured "
                "or could not be found."
            )

        # Resolve logging channel

        log_channel = await self.get_channel(
            STAFF_LOG_CHANNEL_ID
        )

        if log_channel is None:

            return await ctx.send(
                "The staff logging channel is not configured "
                "or could not be found."
            )

        # Build announcement

        announcement = department_data["message"].format(
            user=member.mention,
            staff=ctx.author.mention
        )

        # Send announcement

        try:

            await announcement_channel.send(
                announcement,
                allowed_mentions=discord.AllowedMentions(
                    users=True,
                    roles=False,
                    everyone=False
                )
            )

        except discord.HTTPException:

            return await ctx.send(
                "I couldn't send the hiring announcement. "
                "Check my channel permissions."
            )

        # Build hiring log

        timestamp = discord.utils.utcnow()

        embed = discord.Embed(
            title="New Staff Member Hired",
            color=discord.Color.green(),
            timestamp=timestamp
        )

        embed.add_field(
            name="Applicant",
            value=f"{member.mention}\n`{member.id}`",
            inline=True
        )

        embed.add_field(
            name="Department",
            value=department_name.title(),
            inline=True
        )

        embed.add_field(
            name="Approved By",
            value=f"{ctx.author.mention}\n`{ctx.author.id}`",
            inline=True
        )

        embed.add_field(
            name="Announcement Channel",
            value=announcement_channel.mention,
            inline=False
        )

        embed.set_footer(
            text="Hired Plugin • Recruitment Log"
        )

        # Send hiring log

        try:

            await log_channel.send(embed=embed)

        except discord.HTTPException:

            return await ctx.send(
                "The announcement was sent, but the staff "
                "log could not be delivered. Please check "
                "the logging channel permissions."
            )

        # Confirmation

        await ctx.send(
            f"Successfully announced **{member}** as "
            f"**{department_name.title()}**."
        )


# ==========================================
# ERROR HANDLER
# ==========================================

    @hired.error
    async def hired_error(self, ctx, error):

        if isinstance(error, commands.MissingRequiredArgument):

            await ctx.send(
                "Missing information.\n\n"
                "**Usage:** `.hired @user <department>`\n\n"
                "**Example:** `.hired @user HR`"
            )

        elif isinstance(error, commands.MemberNotFound):

            await ctx.send(
                "I couldn't find that member. "
                "Please mention a valid server member."
            )

        elif isinstance(error, commands.MissingPermissions):

            await ctx.send(
                "You don't have permission to use this command."
            )

        elif isinstance(error, commands.NoPrivateMessage):

            return

        else:

            raise error


# ==========================================
# SETUP
# ==========================================

async def setup(bot):
    await bot.add_cog(Hired(bot))
