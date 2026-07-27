import os
import yt_dlp
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

os.system("apt-get install ffmpeg -y")

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
BASE_ANIME_URL = "https://www.animewitcher.com/anime/one-piece-episode-"
user_data = {}
LAST_EP = 1134

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🎬 افلام", callback_data='type_movie')],
        [InlineKeyboardButton("📺 ون بيس", callback_data='type_anime')]
    ]
    await update.message.reply_text("مرحبا في بوت Anime Witcher \nاختار:", reply_markup=InlineKeyboardMarkup(keyboard))

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id

    if data == 'type_movie':
        user_data[user_id] = {'type': 'movie'}
        await query.message.reply_text("اكتب اسم الفلم:")

    elif data == 'type_anime':
        user_data[user_id] = {'type': 'anime'}
        keyboard = [
            [InlineKeyboardButton("360p", callback_data='q_360'), InlineKeyboardButton("480p", callback_data='q_480')],
            [InlineKeyboardButton("720p", callback_data='q_720'), InlineKeyboardButton("1080p", callback_data='q_1080')]
        ]
        await query.edit_message_text("اختار الجودة:", reply_markup=InlineKeyboardMarkup(keyboard))

    elif data.startswith('q_'):
        quality = data.split('_')[1]
        user_data[user_id]['quality'] = quality
        await show_ranges(query, user_id)

    elif data.startswith('range_'):
        start_ep = int(data.split('_')[1])
        await show_episodes(query, user_id, start_ep)

    elif data.startswith('dl_'):
        ep_num = data.split('_')[1]
        await query.edit_message_text(f"جاري تحميل الحلقة {ep_num} ⏳")
        await download_ep(query, user_id, ep_num)

async def show_ranges(query, user_id):
    keyboard = []
    for i in range(1, LAST_EP+1, 100):
        end = min(i+99, LAST_EP)
        keyboard.append([InlineKeyboardButton(f"{i} - {end}", callback_data=f"range_{i}")])
    await query.edit_message_text("اختار الرينج:", reply_markup=InlineKeyboardMarkup(keyboard))

async def show_episodes(query, user_id, start_ep):
    keyboard = []
    row = []
    for i in range(start_ep, min(start_ep+100, LAST_EP+1)):
        row.append(InlineKeyboardButton(str(i), callback_data=f"dl_{i}"))
        if len(row) == 10:
            keyboard.append(row)
            row = []
    if row: keyboard.append(row)
    await query.edit_message_text(f"الحلقات:", reply_markup=InlineKeyboardMarkup(keyboard))

async def download_ep(query, user_id, ep_num):
    quality = user_data[user_id]['quality']
    url = f"{BASE_ANIME_URL}{ep_num}"
    ydl_opts = {
        'format': f'best[height<={quality}]',
        'outtmpl': f'ep{ep_num}.mp4',
        'merge_output_format': 'mp4',
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        await query.message.reply_video(video=open(f'ep{ep_num}.mp4', 'rb'), caption=f"One Piece {ep_num} - {quality}p")
        os.remove(f'ep{ep_num}.mp4')
    except Exception as e:
