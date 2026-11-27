import sqlite3
import discord
from discord.ext import commands

# Tempat Token bot Discord
TOKEN = "MASUKANN TOKEN_BOT_KAMU_DI_SINI"
NAMA_DATABASE = "ide_konten.db"


def buat_database():
    """Membuat file database, tabel, dan data awal jika belum ada."""
    koneksi = sqlite3.connect(NAMA_DATABASE)
    cursor = koneksi.cursor()

    # Membuat tabel bernama ide_konten.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ide_konten (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tipe TEXT NOT NULL,
            genre TEXT,
            judul TEXT NOT NULL UNIQUE,
            ide TEXT NOT NULL,
            viewer TEXT NOT NULL,
            suka TEXT NOT NULL
        )
    """)

    # Data awal akan dimasukkan ke tabel. Data duplikat dilewati karena judul UNIQUE.
    data_awal = [
        ("vlog", "", "Bromo, Jawa Timur", "Berburu sunrise dan naik jeep di lautan pasir.", "3.000 - 16.000", "210 - 960"),
        ("vlog", "", "Labuan Bajo, NTT", "Island hopping, Pink Beach, dan sunset dari kapal.", "5.000 - 22.000", "300 - 1.320"),
        ("vlog", "", "Malioboro, Yogyakarta", "Kuliner malam dengan budget Rp100.000.", "3.000 - 14.000", "180 - 840"),
        ("vlog", "", "Danau Toba, Sumatera Utara", "Road trip dan mencoba makanan khas Batak.", "2.800 - 13.000", "168 - 780"),
        ("vlog", "", "Kawah Ijen, Jawa Timur", "Mendaki malam dan melihat blue fire dengan aman.", "3.200 - 15.000", "192 - 900"),
        ("vlog", "", "Karimunjawa, Jawa Tengah", "Snorkeling pemula dan menghitung biaya liburan pulau.", "3.500 - 17.000", "210 - 1.020"),
        ("gaming", "MOBA", "Mobile Legends: Bang Bang", "Push rank memakai satu hero selama satu hari.", "5.000 - 30.000", "300 - 1.800"),
        ("gaming", "MOBA", "Honor of Kings", "Mencoba hero baru dan membandingkan gaya bermainnya.", "3.000 - 18.000", "180 - 1.080"),
        ("gaming", "Battle Royale", "Free Fire", "Challenge Booyah hanya dengan loot pertama.", "5.000 - 28.000", "300 - 1.680"),
        ("gaming", "Battle Royale", "PUBG Mobile", "Mabar squad dan mencoba strategi landing yang unik.", "4.000 - 25.000", "240 - 1.500"),
        ("gaming", "Sandbox / Santai", "Minecraft", "Membangun landmark Indonesia dalam mode survival.", "4.000 - 25.000", "240 - 1.500"),
        ("gaming", "Sandbox / Santai", "Roblox", "Mencoba game Roblox paling unik bersama teman.", "6.000 - 35.000", "360 - 2.100"),
        ("gaming", "RPG / Petualangan", "Genshin Impact", "Membantu akun subscriber mengalahkan boss yang sulit.", "3.000 - 20.000", "180 - 1.200"),
        ("gaming", "RPG / Petualangan", "Stardew Valley", "Memulai kebun dari nol selama 30 hari dalam game.", "2.000 - 15.000", "120 - 900"),
        ("gaming", "FPS", "Valorant", "Ranked memakai strategi yang dipilih chat.", "4.000 - 24.000", "240 - 1.440"),
        ("gaming", "FPS", "Call of Duty: Mobile", "Mencoba loadout buatan subscriber.", "3.000 - 20.000", "180 - 1.200"),
    ]
    cursor.executemany("""
        INSERT OR IGNORE INTO ide_konten (tipe, genre, judul, ide, viewer, suka)
        VALUES (?, ?, ?, ?, ?, ?)
    """, data_awal)

    koneksi.commit()  # Menyimpan perubahan ke file ide_konten.db.
    koneksi.close()


def ambil_ide(tipe, genre=""):
    """Mengambil satu ide acak dari SQLite dan mengembalikannya sebagai data."""
    koneksi = sqlite3.connect(NAMA_DATABASE)
    cursor = koneksi.cursor()

    if tipe == "vlog":
        cursor.execute("""
            SELECT judul, ide, viewer, suka FROM ide_konten
            WHERE tipe = ? ORDER BY RANDOM() LIMIT 1
        """, (tipe,))
    else:
        cursor.execute("""
            SELECT judul, ide, viewer, suka FROM ide_konten
            WHERE tipe = ? AND genre = ? ORDER BY RANDOM() LIMIT 1
        """, (tipe, genre))

    hasil = cursor.fetchone()  # Mengambil satu baris hasil SQL.
    koneksi.close()
    return hasil


def buat_embed(judul, data, warna):
    """Membuat kotak hasil agar tampilan Discord lebih rapi."""
    embed = discord.Embed(title=judul, color=warna)
    embed.add_field(name="Ide video", value=data[1], inline=False)
    embed.add_field(name="Estimasi viewer", value=data[2], inline=True)
    embed.add_field(name="Estimasi suka", value=data[3], inline=True)
    embed.set_footer(text="Estimasi hanya contoh, bukan jaminan atau data real-time.")
    return embed


class PilihGenre(discord.ui.Select):
    """Dropdown genre yang muncul setelah tombol Gaming dipilih."""
    def __init__(self):
        pilihan = [
            discord.SelectOption(label="MOBA", emoji="⚔️"),
            discord.SelectOption(label="Battle Royale", emoji="🪂"),
            discord.SelectOption(label="Sandbox / Santai", emoji="🏗️"),
            discord.SelectOption(label="RPG / Petualangan", emoji="🗺️"),
            discord.SelectOption(label="FPS", emoji="🎯"),
        ]
        super().__init__(placeholder="Pilih genre game kamu...", options=pilihan)
        # Menampilkan Genre game yang bisa dipilih oleh pengguna.

    async def callback(self, interaction):
        genre = self.values[0]
        data = ambil_ide("gaming", genre)
        embed = buat_embed(f"🎮 {genre}: {data[0]}", data, discord.Color.green())
        await interaction.response.edit_message(content="Ini rekomendasi ide gaming kamu:", embed=embed, view=None)
# Fungsi di atas membuat dropdown genre game yang muncul setelah tombol Ide Gaming dipilih.

class MenuGenre(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)
        self.add_item(PilihGenre())
# Fungsi MenuGenre di atas menampilkan dropdown genre game yang bisa dipilih oleh pengguna.

class MenuUtama(discord.ui.View):
    """Tombol Ide Vlog dan Ide Gaming."""
    def __init__(self):
        super().__init__(timeout=60)

    @discord.ui.button(label="Ide Vlog", emoji="🎥", style=discord.ButtonStyle.primary)
    async def tombol_vlog(self, interaction, button):
        data = ambil_ide("vlog")
        embed = buat_embed(f"🎥 Ide Vlog: {data[0]}", data, discord.Color.blue())
        await interaction.response.edit_message(content="Ini rekomendasi ide vlog kamu:", embed=embed, view=None)

    @discord.ui.button(label="Ide Gaming", emoji="🎮", style=discord.ButtonStyle.success)
    async def tombol_gaming(self, interaction, button):
        await interaction.response.edit_message(content="Pilih genre game yang ingin kamu buat kontennya:", embed=None, view=MenuGenre())


intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    print(f"Bot sudah online sebagai {bot.user}")


@bot.command()
async def ide(ctx):
    await ctx.send("Pilih jenis ide konten yang kamu mau:", view=MenuUtama())


buat_database()  # Baris ini membuat ide_konten.db saat bot pertama kali dijalankan.

if TOKEN == "MASUKKAN_TOKEN_BOT_KAMU_DI_SINI":
    print("Masukkan token bot kamu terlebih dahulu pada variabel TOKEN.")
else:
    bot.run(TOKEN)
