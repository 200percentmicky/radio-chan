from __future__ import annotations
from typing import TYPE_CHECKING

import asyncio
import logging
import lava_lyra

from redbot.core import commands, Config
from redbot.core.errors import CogLoadError
from .audio import AudioMixin
from .errors import LiveBroadcastNotAllowed, NoActivePlayer, NotInVc

if TYPE_CHECKING:
    from redbot.core.bot import Red

log = logging.getLogger('red.radiochan');

class RadioChan(AudioMixin, commands.Cog):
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
        self.config: Config = Config.get_conf(self, identifier=4972626118, force_registration=True)
        default_guild = {
            "allow_filters": True,
            "allow_links": True,
            "default_volume": 100,
            "dj": None,
            "dj_mode": False,
            "explicit_tracks": True,
            "nsfw_websites": False,
            "leave_on_empty": True,
            "leave_on_finish": True,
            "leave_on_stop": True,
            "max_time": 0,
            "max_queue_limit": 0,
            "max_volume": 1000,
            "now_playing_alert": True,
            "text_channel": None,
            "vc_status": True,
            "voice_channel": None
        }
        self.config.register_guild(**default_guild)

    async def start_nodes(self) -> None:
        await self.bot.wait_until_red_ready()

        try:
            self.node = await lava_lyra.NodePool.create_node(
                bot=self.bot,
                host="127.0.0.1",
                port=3000,
                password="youshallnotpass",
                identifier="MAIN",
                logger=log,
                search=True
            )
            log.info("Connected to the audio server and the node is ready.")
        except lava_lyra.NodeNotAvailable as e:
            await self.bot.send_to_owners(
                "\n\n:warning: **No valid audio server was found.**\n"
                "For Radio-chan to work properly, make sure that you have either "
                "Lavalink or NodeLink running and configured correctly. Please "
                "read the instructions below on how to set them up.\n\n"
                "- **Set up Lavalink:** <https://lavalink.dev/getting-started>\n"
                "- **Set up NodeLink:** <https://nodelink.js.org/docs#lets-get-you-running>\n\n"
                f"Additional details for nerds: `{e}`"
            )

    async def cog_load(self) -> None:
        self.start_task = asyncio.create_task(self.start_nodes())

    async def cog_unload(self):
        try:
            await self.node.disconnect()
        except:
            pass

        if self.start_task and not self.start_task.done():
            await self.start_task.cancel()

    async def cog_command_error(self, ctx: commands.Context, error: commands.CommandError):
        _error = getattr(error, "original", error)

        match _error:
            case LiveBroadcastNotAllowed():
                await ctx.send(":x: This command cannot be used during live broadcasts.")
            case NoActivePlayer():
                await ctx.send(":warning: Nothing is currently playing right now.")
            case NotInVc():
                await ctx.send(":warning: You're not in a voice channel.")
            case _:
                await self.bot.on_command_error(ctx, error, unhandled_by_cog=True)