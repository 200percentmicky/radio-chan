from __future__ import annotations
from typing import TYPE_CHECKING

import logging
import lava_lyra

from redbot.core import commands
from .audio import PlayerMixin

if TYPE_CHECKING:
    from redbot.core.bot import Red

log = logging.getLogger('red.radio-chan.audio');

class RadioChan(PlayerMixin, commands.Cog):
    """
    Radio-chan
    
    An alternative to Red's audio cog with support for Lavalink v4 and Nodelink v3.
    """
    def __init__(self, bot: Red):
        self.bot = bot
        self.node: lava_lyra.Node | None = None

    async def start_nodes(self) -> None:
        await self.bot.wait_until_red_ready()

        log.info("Connecting node...")
        try:
            self.node = await lava_lyra.NodePool.create_node(
                bot=self.bot,
                host="127.0.0.1",
                port=3000,
                password="youshallnotpass",
                identifier="MAIN",
            )
            log.info("Node is ready.")
        except lava_lyra.NodeCreationError as e:
            log.error(f"Cannot connect to node: {e}")

    async def cog_load(self) -> None:
        await self.start_nodes()

    async def cog_unload(self):
        await self.node.disconnect()

    async def cog_command_error(self, ctx: commands.Context, error: commands.CommandError):
        _error = getattr(error, "original", error)

        match _error:
            case _:
                await self.bot.on_command_error(ctx, error, unhandled_by_cog=True)