
from .hired import Hired


async def setup(bot):
    await bot.add_cog(Hired(bot))
