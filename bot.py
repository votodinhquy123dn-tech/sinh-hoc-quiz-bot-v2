import os
import threading
from flask import Flask
import discord
from discord import app_commands
from google import genai

app = Flask(__name__)

@app.get("/")
def home():
    return "OK", 200

def run_web():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

class QuizBot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        await self.tree.sync()

bot = QuizBot()
gemini_client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

@bot.event
async def on_ready():
    print(f"READY: {bot.user}")

@bot.tree.command(name="quiz", description="Tạo 1 câu hỏi trắc nghiệm Sinh học")
@app.commands.describe(chu_de="Chủ đề, ví dụ: tế bào, di truyền, quang hợp")
async def quiz(interaction: discord.Interaction, chu_de: str = "Sinh học 11"):
    await interaction.response.defer()
    resp = gemini_client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Tạo 1 câu hỏi trắc nghiệm ngắn về {chu_de}, kèm 4 đáp án A/B/C/D và đáp án đúng ở cuối.",
    )
    await interaction.followup.send(resp.text[:1900])

token = os.environ.get("DISCORD_TOKEN")
if not token:
    raise RuntimeError("Thiếu DISCORD_TOKEN")

threading.Thread(target=run_web, daemon=True).start()
bot.run(token)
