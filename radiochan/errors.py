from __future__ import annotations
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from .radiochan import RadioChan
    from lava_lyra import Player

from redbot.core.commands import Context, CommandError

class LiveBroadcastNotAllowed(CommandError):
    """
    Raised if a command that modifies a stream is being used on a live stream.
    """
    pass

class NotInVc(CommandError):
    """
    Raised if the user is not connected to a voice channel.
    """
    pass

class NoActivePlayer(CommandError):
    """
    Raised if there is no active player in the guild.
    """
    pass

class NotADj(CommandError):
    """
    Raised if the user is not a DJ on the guild.
    """
    pass

async def live_broadcast_not_allowed(ctx: Context):
    """
    Checks to see if the current track is a live stream. If it is a live
    stream, it must return False.

    This should be used to block commands that modify streams from being
    used on a live stream, such as `[p]seek`.
    """

    cog = cast("RadioChan", ctx.cog)
    player: Player = cog.node.get_player(ctx.guild.id)

    if player.current.is_stream:
        raise LiveBroadcastNotAllowed()

    return True

async def user_in_vc(ctx: Context):
    """
    Checks to see if the author is present in a voice channel.
    """
    if ctx.author.voice is None:
        raise NotInVc()
    
    return True

async def active_player(ctx: Context):
    """
    Checks to see if there is an active player.
    """
    cog = cast("RadioChan", ctx.cog)
    player: Player = cog.node.get_player(ctx.guild.id)

    if player is None:
        raise NoActivePlayer()
    
    return True