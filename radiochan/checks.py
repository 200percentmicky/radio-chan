from redbot.core import commands

def slash_only():
    async def predicate(ctx: commands.Context) -> bool:
        return ctx.interaction is not None

    return commands.check(predicate)