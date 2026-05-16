from config import *
from logic import *
import discord
from discord.ext import commands
from config import TOKEN

# Menginisiasi pengelola database
manager = DB_Map("database.db")

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

@bot.event
async def on_ready():
    print("Bot started")

@bot.command()
async def start(ctx: commands.Context):
    await ctx.send(f"Halo, {ctx.author.name}. Masukkan !help_me untuk mengeksplorasi daftar perintah yang tersedia")

@bot.command()
async def help_me(ctx: commands.Context):
    await ctx.send(
        "**Daftar Perintah:**\n"
        "`!show_city <city>` - Tampilkan 1 kota.\n"
        "`!show_filtered <negara> <populasi>` - Cari kota di negara tertentu (Contoh: !show_filtered Indonesia 1000000).\n"
        "`!info <city>` - Cek cuaca dan waktu lokal kota.\n"
        "`!remember_city <city>` - Simpan kota favorit."
    )

# Fitur Baru: Menampilkan kota berdasarkan filter
@bot.command()
async def show_filtered(ctx, country: str = None, min_pop: int = 0):
    cities = manager.select_cities_by_params(country, min_pop)
    if cities:
        filename = f'{ctx.author.id}_filtered.png'
        # Ambil maksimal 15 kota agar peta tidak berantakan
        manager.create_graph(filename, cities[:15], marker_color='blue')
        await ctx.send(f"Menampilkan kota di {country} dengan populasi > {min_pop}:", file=discord.File(filename))
    else:
        await ctx.send("Tidak ditemukan kota yang sesuai kriteria.")

@bot.command()
async def info(ctx, *, city_name: str = None):
    if not city_name:
        await ctx.send("Tolong masukkan nama kota! Contoh: `!info Jakarta`")
        return
    
    info_text = manager.get_city_info(city_name)
    await ctx.send(f"**Informasi Kota: {city_name}**\n{info_text}")
        

@bot.command()
async def show_city(ctx: commands.Context, city_name="", color="red"):
    if not city_name:
        await ctx.send("Format: !show_city <nama_kota> <warna>")
        return
    # Kirim parameter warna ke logic
    manager.create_graph(f'{ctx.author.id}.png', [city_name], marker_color=color)
    await ctx.send(file=discord.File(f'{ctx.author.id}.png'))

@bot.command()
async def show_my_cities(ctx: commands.Context):
    cities = manager.select_cities(ctx.author.id)  # Mengambil daftar kota yang disimpan oleh pengguna

    if cities:
        manager.create_graph(f'{ctx.author.id}_cities.png', cities)
        await ctx.send(file=discord.File(f'{ctx.author.id}_cities.png'))
    else:
        await ctx.send("Belum ada kota yang kamu simpan.")
        
@bot.command()
async def remember_city(ctx: commands.Context, *, city_name=""):
    if manager.add_city(ctx.author.id, city_name):  # Memeriksa apakah kota ada dalam database; jika ya, menambahkannya ke memori pengguna
        await ctx.send(f'Kota {city_name} telah berhasil disimpan!')
    else:
        await ctx.send("Format tidak benar. Silakan masukkan nama kota dalam bahasa Inggris, dengan spasi setelah perintah.")

if __name__ == "__main__":
    bot.run(TOKEN)