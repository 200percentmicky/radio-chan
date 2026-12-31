from .radiochan import RadioChan

async def setup(bot):
    await bot.add_cog(RadioChan(bot))