from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .radiochan import RadioChan

import discord
import lava_lyra
import math

from .checks import slash_only, active_player, user_in_vc
from redbot.core import commands, app_commands

class PlayerMixin:
    async def join_voice(self: RadioChan, ctx: commands.Context, channel: discord.VoiceChannel) -> discord.VoiceProtocol:
        return await channel.connect(cls=lava_lyra.Player)

    @commands.hybrid_group(name="audio", invoke_without_command=True, hidden=True)
    @slash_only()
    async def audio(self: RadioChan, ctx: commands.Context):
        """
        Main audio command. 
        """
        pass

    @audio.command(name="join", description="Connects to a voice channel.")
    @user_in_vc()
    async def audio_join(self: RadioChan, ctx: commands.Context) -> None:
        channel = ctx.author.voice.channel
        perms = channel.permissions_for(ctx.guild.me)

        if not perms.connect:
            return await ctx.send(f":no_entry_sign: Missing **Connect** permissions for <#{channel.id}>")

        try:
            await self.join_voice(ctx, channel)
            if ctx.command in (self.join, self.audio_join):
                await ctx.send(f":inbox_tray: Joined <#{channel.id}>")
        except discord.ClientException:
            pass

    @audio.command(name="play", description="Plays a track from a URL or a search phrase.")
    @app_commands.describe(search="The track to search for.")
    @user_in_vc()
    async def audio_play(self: RadioChan, ctx: commands.Context, *, search: str) -> None:
        if not ctx.voice_client:
            try:
                await ctx.invoke(self.join)
            except:
                return

        player: lava_lyra.Player | discord.VoiceProtocol = ctx.voice_client

        try:
            results = await player.get_tracks(query=search)
        except (lava_lyra.TrackLoadError, KeyError):
            return await ctx.reply(f":warning: No results found or the URL is not supported.", mention_author=False)

        try:
            if isinstance(results, lava_lyra.Playlist):
                await player.play(track=results.tracks[0])
            else:
                await player.play(track=results[0])
        except (lava_lyra.TrackLoadError, lava_lyra.LyraException) as e:
            return await ctx.send(f":x: An error occured while loading the track: `{e}`")

        return await ctx.send(f"🎶 Added **{results[0].title}** to the queue at position `{results[0].position + 1}`")

    @audio.command(name="stop", description="Stops the active player.")
    @user_in_vc()
    @active_player()
    async def audio_stop(self: RadioChan, ctx: commands.Context) -> None:
        player = self.node.get_player(ctx.guild.id)

        await player.stop()
        await player.destroy()

        return await ctx.send(":stop_button: The player has been stopped.")

    @audio.command(name="volume", description="Change or view the player's volume.")
    @app_commands.describe(value="The number to set the volume to.")
    @user_in_vc()
    @active_player()
    async def audio_volume(self: RadioChan, ctx: commands.Context, *, value: app_commands.Range[int, 1, 1000] = None) -> None:
        player = self.node.get_player(ctx.guild.id)
        volume = player.volume

        volume_icon_list = {
            0: "🔇",
            25: "🔈",
            50: "🔉",
            100: "🔊",
            150: "🔈⚡",
            500: "🔈💢",
            1000: "🔈😂👌"
        }
        volume_icon = int(math.ceil(volume / 50) * 50)

        # Either the math doesn't math right when rounding to 50 because math is math, or I'm retarded.
        if volume > 150 or volume < 500:
            volume_icon = 150

        if volume > 500 or volume <= 999:
            volume_icon = 500

        if volume == 1000:
            volume_icon = 1000

        if value is None:
            return await ctx.send(f"{volume_icon_list[volume_icon]} Current volume is `{volume}`.")

        if value < 1 or value > 1000:
            return await ctx.send(":warning: Volume must be between 1 to 1000.")

        await player.set_volume(volume=value)
        return await ctx.send(f"{volume_icon_list[volume_icon]} Volume set to `{value}`.")

    # Ain't no way in hell I'm making people type "[p]audio play".
    @commands.command(name='join', aliases=['connect'])
    @user_in_vc()
    async def join(self: RadioChan, ctx: commands.Context) -> None:
        """Connects to a voice channel."""
        await ctx.invoke(self.audio_join)

    @commands.command(name='play', aliases=['p'])
    @user_in_vc()
    async def play(self: RadioChan, ctx: commands.Context, *, search: str) -> None:
        """Plays a track from a URL or a search phrase."""
        await ctx.invoke(self.audio_play, search=search)

    @commands.command(name='stop')
    @user_in_vc()
    @active_player()
    async def stop(self: RadioChan, ctx: commands.Context) -> None:
        """Stops the active player."""
        await ctx.invoke(self.audio_stop)

    @commands.command(name="volume", aliases=['vol'])
    @user_in_vc()
    @active_player()
    async def volume(self: RadioChan, ctx: commands.Context, *, value: int = None) -> None:
        """Change or view the player's volume."""
        await ctx.invoke(self.audio_volume, value=value)