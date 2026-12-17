from __future__ import annotations
from typing import TYPE_CHECKING

from redbot.core.errors import CogLoadError
from .radiochan import RadioChan

if TYPE_CHECKING:
    from redbot.core.bot import Red

async def setup(bot: Red):
    if bot.get_cog("Audio") is not None:
        raise CogLoadError(
            "\n\n:octagonal_sign: **Audio is still loaded!**\n"
            "It looks like you're trying to load Radio-chan "
            "while Red's audio cog is still loaded. Please "
            "unload Red's audio cog by running `[p]unload audio` "
            "as it conflicts with Radio-chan."
        )

    await bot.add_cog(RadioChan(bot))