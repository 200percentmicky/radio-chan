from __future__ import annotations
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from .radiochan import RadioChan

from redbot.core import commands

#class NotInVc(commands.CheckFailure):
#    """
#    Raises if the user is not in a voice channel.
#    """
#    pass
#
#class NoActivePlayer(commands.CheckFailure):
#    """
#    Raises if there is no active player in the guild.
#    """
#    pass

def slash_only():
    """
    Makes the hybrid command only execute as a slash command.
    """
    async def predicate(ctx: commands.Context) -> bool:
        return ctx.interaction is not None

    return commands.check(predicate)