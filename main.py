import os, asyncio, yt_dlp, json
from telegram import Update
from telegram.ext import Application, MessageHandler, CommandHandler, filters, ContextTypes
from moviepy.editor import VideoFileClip

# إعداداتك الخاصة
TOKEN = "7651066372:AAHc8VMkjzPXIYoEaYdZRS0kFQ8PLGk2uIo"
ADMIN_ID = 1305852168 

def process_video_compatible(raw_path):
    final_path = f"clean_{raw_path}"
    try:
        clip = VideoFileClip(raw_path)
        w, h = clip.size
        # قص العلامة المائية العلوية والسفلية لضمان عمل الفيديو
        cropped_clip = clip.crop(y1=40, y2=h-100) 
        cropped_clip.write_videofile(final_path, codec="libx264", audio_codec="aac", verbose=False, logger=None)
        clip.close()
        os.remove(raw_path)
        return final_path
    except: return raw_path

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    # تحويل اسم المستخدم لرابط تلقائياً
    url = text if "snapchat.com" in text else f"https://www.snapchat.com/add/{text.replace('@', '')}"
    
    status = await update.message.reply_text("جاري استخراج الفيديو من سناب شات... ⏳")
    ydl_opts = {'format': 'best', 'outtmpl': 'snap_%(id)s.mp4', 'quiet': True}
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = await asyncio.to_thread(ydl.extract_info, url, download=True)
            raw_file = ydl.prepare_filename(info)
            clean_file = await asyncio.to_thread(process_video_compatible, raw_file)
            await update.message.reply_video(video=open(clean_file, 'rb'), caption="تم التحميل والقص بنجاح ✅")
            if os.path.exists(clean_file): os.remove(clean_file)
            await status.delete()
    except Exception as e:
        await update.message.reply_text("عذراً، تأكد أن الحساب عام وبه ستوريات حالياً.")

async def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", lambda u,c: u.message.reply_text("أرسل اسم مستخدم سناب شات للتحميل.")))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    import nest_asyncio
    nest_asyncio.apply()
    await app.run_polling()

if __name__ == '__main__':
    asyncio.run(main())
