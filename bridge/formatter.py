from __future__ import annotations

import html

import discord


def format_discord_message(message: discord.Message) -> str:
    guild_name = html.escape(message.guild.name if message.guild else "DM")
    channel_name = html.escape(message.channel.name if hasattr(message.channel, "name") else "unknown")
    author = html.escape(message.author.display_name)
    content = html.escape(message.content.strip() or "(bos mesaj)")

    lines = [
        "<b>Discord bildirimi</b>",
        f"<b>Sunucu:</b> {guild_name}",
        f"<b>Kanal:</b> #{channel_name}",
        f"<b>Gonderen:</b> {author}",
        "",
        content,
    ]

    if message.attachments:
        lines.append("")
        lines.append("<b>Ekler:</b>")
        for attachment in message.attachments:
            lines.append(html.escape(attachment.url))

    if message.embeds:
        lines.append("")
        lines.append("<b>Embed ozetleri:</b>")
        for embed in message.embeds[:3]:
            title = html.escape(embed.title or "Basliksiz embed")
            description = html.escape((embed.description or "").strip())
            lines.append(f"- {title}")
            if description:
                lines.append(description[:300])

    return "\n".join(lines)

