import asyncio
import logging
import discord
import lava_lyra

from redbot.core import commands, app_commands

log = logging.getLogger('red.radio-chan.audio');

class RadioChan(commands.Cog):
    def __init__(self, bot):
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

    def slash_only():
        async def predicate(ctx: commands.Context) -> bool:
            return ctx.interaction is not None

        return commands.check(predicate)

    async def join_voice(self, ctx: commands.Context, channel: discord.VoiceChannel) -> discord.VoiceProtocol:
        return await channel.connect(cls=lava_lyra.Player)

    @commands.hybrid_group(name="audio", invoke_without_command=True, hidden=True)
    @slash_only()
    async def audio(self, ctx: commands.Context):
        """
        Main audio command. 
        """
        pass

    @audio.command(name="join", description="Connects to a voice channel.")
    async def audio_join(self, ctx: commands.Context) -> None:
        if not ctx.author.voice:
            return await ctx.send(":warning: You're not in a voice channel.")

        channel: discord.VoiceChannel = getattr(ctx.author.voice, "channel", None)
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
    async def audio_play(self, ctx: commands.Context, *, search: str) -> None:
        if not ctx.voice_client:
            try:
                await ctx.invoke(self.join)
            except:
                return

        player: lava_lyra.Player | discord.VoiceProtocol = ctx.voice_client

        results = await player.get_tracks(query=search)

        if not results:
            return await ctx.send(f":warning: No results were found for `{search}`.")

        if isinstance(results, lava_lyra.Playlist):
            await player.play(track=results.tracks[0])
        else:
            await player.play(track=results[0])

        return await ctx.send(f"🎶 Added **{results[0].title}** to the queue at position `{results[0].position + 1}`")

    @audio.command(name="stop", description="Stops the active player.")
    async def audio_stop(self, ctx: commands.Context) -> None:
        if not ctx.author.voice:
            return await ctx.send(":warning: You're not in a voice channel.")

        player = self.node.get_player(ctx.guild.id)

        if not player:
            return await ctx.send(":warning: Nothing is currently playing right now.")

        await player.stop()
        await player.destroy()

        return await ctx.send(":stop_button: The player has been stopped.")


    # Ain't no way in hell I'm making people type "[p]audio play".
    @commands.command(name='join', aliases=['connect'])
    async def join(self, ctx: commands.Context) -> None:
        """Connects to a voice channel."""
        await ctx.invoke(self.audio_join)

    @commands.command(name='play', aliases=['p'])
    async def play(self, ctx: commands.Context, *, search: str) -> None:
        """Plays a track from a URL or a search phrase."""
        await ctx.invoke(self.audio_play, search=search)

    @commands.command(name='stop')
    async def stop(self, ctx: commands.Context) -> None:
        """Stops the active player."""
        await ctx.invoke(self.audio_stop)