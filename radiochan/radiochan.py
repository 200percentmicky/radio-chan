from __future__ import annotations
from typing import TYPE_CHECKING

import asyncio
import logging
import lava_lyra

from redbot.core import commands
from redbot.core.errors import CogLoadError
from .audio import PlayerMixin
from .errors import NoActivePlayer, NotInVc

if TYPE_CHECKING:
    from redbot.core.bot import Red

log = logging.getLogger('red.radiochan');

class RadioChan(PlayerMixin, commands.Cog):
    """
    Radio-chan
    
    An alternative to Red's audio cog with support for Lavalink v4 and Nodelink v3.

    > :warning: **Work in progress**
    > This cog is a work in progress and is no where near production ready. Expect for there to be a lot of bugs.
    """
    def __init__(self, bot: Red):
        self.bot = bot
        self.node: lava_lyra.Node | None = None
        self.start_task: asyncio.Task | None = None

    async def start_nodes(self) -> None:
        await self.bot.wait_until_red_ready()

        log.info("Connecting to audio server...")
        try:
            self.node = await lava_lyra.NodePool.create_node(
                bot=self.bot,
                host="127.0.0.1",
                port=3000,
                password="youshallnotpass",
                identifier="MAIN",
            )
            log.info("Connected to the audio server and the node is ready.")
        except lava_lyra.NodeNotAvailable as e:
            log.error(f"Cannot connect to node: {e}")
            raise CogLoadError(
                "\n\n:warning: **Audio server not found.**\n "
                "Make sure you have a Lavalink or Nodelink server "
                "running before you load this cog. Please read the "
                "instructions below on setting up either a Lavalink "
                "server or a Nodelink server.\n "
                "- **[Setup Lavalink](https://lavalink.dev/getting-started)**\n "
                "- **[Setup Nodelink](https://nodelink.js.org/docs#lets-get-you-running)**"
            )

    async def cog_load(self) -> None:
        self.start_task = asyncio.create_task(self.start_nodes())

    async def cog_unload(self):
        await self.node.disconnect()

        if self.start_task and not self.start_task.done():
            await self.start_task.cancel()

    async def cog_command_error(self, ctx: commands.Context, error: commands.CommandError):
        _error = getattr(error, "original", error)

        match _error:
            case NoActivePlayer():
                await ctx.send(":warning: Nothing is currently playing right now.")
            case NotInVc():
                await ctx.send(":warning: You're not in a voice channel.")
            case _:
                await self.bot.on_command_error(ctx, error, unhandled_by_cog=True)