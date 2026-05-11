from urllib.parse import quote_plus
from pathlib import Path
import os

import discord
from discord import app_commands

DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
SERVER_ADDRESS = os.getenv('SERVER_ADDRESS')
UPLOADS_PATH = Path(os.getenv('UPLOADS_PATH') or '/uploads')
MAX_SIZE = 2_000_000

class UrlView(discord.ui.View):
    def __init__(self, url: str):
        super().__init__()

        self.add_item(
            discord.ui.Button(label='View File', url=url)
        )


class MyClient(discord.Client):
    user: discord.ClientUser

    def __init__(self, *, _intents: discord.Intents):
        super().__init__(intents=_intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

intents = discord.Intents.default()
client = MyClient(_intents=intents)

@client.event
async def on_ready():
    print(f'Logged in as {client.user} (ID: {client.user.id})')
    print('------')

@client.tree.context_menu(name='Upload File')
async def upload_file(interaction: discord.Interaction, message: discord.Message):
    if not message.attachments:
        return await interaction.response.send_message('Message has no attachments!', ephemeral=True)

    html_attachments = [a for a in message.attachments if a.filename.endswith('.html') or a.filename.endswith('.htm')]

    if not html_attachments:
        return await interaction.response.send_message('Message has no HTML attachments!', ephemeral=True)

    html_attachment = html_attachments[0]

    new_filename = quote_plus(f'{message.id}-{html_attachment.filename}')
    upload_path = UPLOADS_PATH / new_filename
    upload_link = SERVER_ADDRESS + '/' + new_filename

    if len(upload_link) >= 2000:
        return await interaction.response.send_message('Filename too long!', ephemeral=True)

    if html_attachment.size > MAX_SIZE:
        return await interaction.response.send_message('File too big! (>2MB)', ephemeral=True)

    if upload_path.is_file():
        return await interaction.response.send_message(
            'File is already uploaded!',
            view=UrlView(upload_link),
            ephemeral=True
        )

    await html_attachment.save(upload_path)

    await interaction.response.send_message(
        'File has been uploaded!',
        view=UrlView(upload_link),
        ephemeral=True
    )


if __name__ == '__main__':
    if not DISCORD_TOKEN:
        print('DISCORD_TOKEN env variable not set')
        exit(1)

    if not SERVER_ADDRESS:
        print('SERVER_ACCESS env variable not set')
        exit(1)

    SERVER_ADDRESS = SERVER_ADDRESS.strip(' \n/')

    os.makedirs(UPLOADS_PATH, exist_ok=True)
    client.run(DISCORD_TOKEN)
