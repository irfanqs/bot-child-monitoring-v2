from telegram import Update, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from config import ROLE_SELECTION, NAME_INPUT
from data import (
    GURU_LIST, MURID_LIST, ORANG_TUA_LIST,
    get_user_info, set_guru_telegram_id, 
    set_murid_telegram_id, set_ortu_telegram_id,
    get_guru_by_id, get_murid_by_id, get_ortu_by_id
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /start"""
    telegram_id = str(update.effective_user.id)
    
    # Cek apakah user sudah terdaftar di data hardcode
    user_info = get_user_info(telegram_id)
    
    if user_info:
        role = user_info["role"]
        data = user_info["data"]
        await update.message.reply_text(
            f"Halo {data['nama']}! 👋\n\n"
            f"Anda sudah terdaftar sebagai {role.upper()}.\n"
            f"Gunakan /help untuk melihat daftar perintah yang tersedia."
        )
        return ConversationHandler.END
    
    # Jika belum terdaftar, mulai proses registrasi dengan inline keyboard
    keyboard = [
        [InlineKeyboardButton("👨‍👩‍👧 Orang Tua", callback_data="role_parent")],
        [InlineKeyboardButton("👨‍🏫 Guru", callback_data="role_teacher")],
        [InlineKeyboardButton("👶 Murid", callback_data="role_child")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "Selamat datang di Bot Monitoring Anak! 🎓\n\n"
        "Untuk memulai, silakan pilih peran Anda:",
        reply_markup=reply_markup
    )
    
    return ROLE_SELECTION

async def role_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk pemilihan role (callback dari inline keyboard)"""
    query = update.callback_query
    await query.answer()
    
    callback_data = query.data
    
    if callback_data == "role_parent":
        context.user_data['role'] = 'parent'
        role_name = "Orang Tua"
        data_list = ORANG_TUA_LIST
    elif callback_data == "role_teacher":
        context.user_data['role'] = 'teacher'
        role_name = "Guru"
        data_list = GURU_LIST
    elif callback_data == "role_child":
        context.user_data['role'] = 'child'
        role_name = "Murid"
        data_list = MURID_LIST
    else:
        await query.edit_message_text("Pilihan tidak valid.")
        return ConversationHandler.END
    
    # Buat inline keyboard dengan daftar nama
    keyboard = []
    for person in data_list:
        # Skip jika sudah terdaftar
        if person['telegram_id'] is None:
            callback_key = f"select_{context.user_data['role']}_{person['id']}"
            keyboard.append([InlineKeyboardButton(person['nama'], callback_data=callback_key)])
    
    if not keyboard:
        await query.edit_message_text(
            f"Maaf, semua akun {role_name} sudah terdaftar.\n"
            "Hubungi admin untuk informasi lebih lanjut."
        )
        return ConversationHandler.END
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        f"Anda memilih sebagai {role_name}.\n\n"
        f"Silakan pilih nama Anda dari daftar:",
        reply_markup=reply_markup
    )
    
    return NAME_INPUT

async def name_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk konfirmasi pemilihan nama (callback dari inline keyboard)"""
    query = update.callback_query
    await query.answer()
    
    callback_data = query.data
    telegram_id = str(update.effective_user.id)
    
    # Parse callback data: select_{role}_{id}
    parts = callback_data.split('_')
    if len(parts) < 3:
        await query.edit_message_text("Terjadi kesalahan. Silakan coba lagi dengan /start")
        return ConversationHandler.END
    
    role = parts[1]
    person_id = '_'.join(parts[2:])  # Handle ID dengan underscore
    
    # Set telegram ID berdasarkan role
    success = False
    person_data = None
    
    if role == 'parent':
        success = set_ortu_telegram_id(person_id, telegram_id)
        person_data = get_ortu_by_id(person_id)
        role_text = "Orang Tua"
        next_step = "\n\n📌 Langkah Selanjutnya:\nHubungi admin untuk mengatur koneksi dengan anak Anda."
        
    elif role == 'teacher':
        success = set_guru_telegram_id(person_id, telegram_id)
        person_data = get_guru_by_id(person_id)
        role_text = "Guru"
        next_step = "\n\n📌 Langkah Selanjutnya:\nGunakan /my_students untuk melihat daftar murid."
        
    elif role == 'child':
        success = set_murid_telegram_id(person_id, telegram_id)
        person_data = get_murid_by_id(person_id)
        role_text = "Murid"
        next_step = "\n\n📌 Langkah Selanjutnya:\nHubungi admin untuk mengatur koneksi."
    else:
        await query.edit_message_text("Role tidak valid.")
        return ConversationHandler.END
    
    if success and person_data:
        info_text = f"✅ Registrasi Berhasil!\n\nNama: {person_data['nama']}\nRole: {role_text}\n{next_step}"
        await query.edit_message_text(info_text)
    else:
        await query.edit_message_text("❌ Terjadi kesalahan saat registrasi. Silakan coba lagi.")
    
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk membatalkan conversation"""
    await update.message.reply_text(
        "Proses registrasi dibatalkan. Gunakan /start untuk memulai kembali.",
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /help"""
    telegram_id = str(update.effective_user.id)
    user_info = get_user_info(telegram_id)
    
    if not user_info:
        await update.message.reply_text(
            "Anda belum terdaftar. Gunakan /start untuk memulai registrasi."
        )
        return
    
    help_text = "📋 Daftar Perintah:\n\n/start - Memulai bot\n/help - Bantuan\n/status - Cek status\n/setup_connections - Setup relasi (Admin)"
    await update.message.reply_text(help_text)

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /status"""
    telegram_id = str(update.effective_user.id)
    user_info = get_user_info(telegram_id)
    
    if not user_info:
        await update.message.reply_text(
            "Anda belum terdaftar. Gunakan /start untuk memulai registrasi."
        )
        return
    
    role = user_info["role"]
    data = user_info["data"]
    
    status_text = f"👤 Status Akun\n\nNama: {data['nama']}\nRole: {role.upper()}\nTelegram ID: {telegram_id}"
    await update.message.reply_text(status_text)
