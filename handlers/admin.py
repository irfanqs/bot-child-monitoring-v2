from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from data import (
    GURU_LIST, MURID_LIST, ORANG_TUA_LIST,
    link_murid_to_ortu, link_murid_to_guru,
    set_device_to_murid, get_murid_by_id,
    get_ortu_by_id, get_guru_by_id
)
from config import *

# States untuk setup connections
SELECT_MURID, SELECT_ORTU, SELECT_GURU, SELECT_DEVICE = range(10, 14)

async def setup_connections(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mulai proses setup koneksi"""
    keyboard = []
    
    for murid in MURID_LIST:
        display = f"{murid['nama']} - Kelas {murid['kelas']}"
        if murid['orang_tua_id']:
            display += " ✅ Ortu"
        if murid['guru_id']:
            display += " ✅ Guru"
            
        keyboard.append([InlineKeyboardButton(display, callback_data=f"setup_murid_{murid['id']}")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🔧 Setup Koneksi\n\nPilih murid yang akan diatur:",
        reply_markup=reply_markup
    )
    
    return SELECT_MURID

async def select_murid_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Callback setelah murid dipilih"""
    query = update.callback_query
    await query.answer()
    
    murid_id = query.data.replace("setup_murid_", "")
    context.user_data['selected_murid'] = murid_id
    
    murid = get_murid_by_id(murid_id)
    
    keyboard = [
        [InlineKeyboardButton("👨‍👩‍👧 Hubungkan Orang Tua", callback_data="link_ortu")],
        [InlineKeyboardButton("👨‍🏫 Hubungkan Guru", callback_data="link_guru")],
        [InlineKeyboardButton("📱 Set Device IoT", callback_data="link_device")],
        [InlineKeyboardButton("❌ Batal", callback_data="cancel_setup")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    info = f"Murid: {murid['nama']}\n"
    if murid.get('orang_tua_id'):
        ortu = get_ortu_by_id(murid['orang_tua_id'])
        info += f"Orang Tua: {ortu['nama']}\n"
    if murid.get('guru_id'):
        guru = get_guru_by_id(murid['guru_id'])
        info += f"Guru: {guru['nama']}\n"
    if murid.get('device_id'):
        info += f"Device: {murid['device_id']}\n"
    
    await query.edit_message_text(
        f"📋 Info Murid:\n\n{info}\nPilih aksi:",
        reply_markup=reply_markup
    )
    
    return SELECT_ORTU

async def link_ortu_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mulai proses link orang tua"""
    query = update.callback_query
    await query.answer()
    
    keyboard = []
    for ortu in ORANG_TUA_LIST:
        display = ortu['nama']
        if ortu['telegram_id']:
            display += " ✅"
        keyboard.append([InlineKeyboardButton(display, callback_data=f"ortu_{ortu['id']}")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "Pilih Orang Tua:",
        reply_markup=reply_markup
    )
    
    return SELECT_GURU

async def link_ortu_finish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Finish link orang tua"""
    query = update.callback_query
    await query.answer()
    
    ortu_id = query.data.replace("ortu_", "")
    murid_id = context.user_data['selected_murid']
    
    success = link_murid_to_ortu(murid_id, ortu_id)
    
    if success:
        murid = get_murid_by_id(murid_id)
        ortu = get_ortu_by_id(ortu_id)
        await query.edit_message_text(
            f"✅ Berhasil menghubungkan!\n\n"
            f"Murid: {murid['nama']}\n"
            f"Orang Tua: {ortu['nama']}"
        )
    else:
        await query.edit_message_text("❌ Gagal menghubungkan!")
    
    return ConversationHandler.END

async def link_guru_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mulai proses link guru"""
    query = update.callback_query
    await query.answer()
    
    keyboard = []
    for guru in GURU_LIST:
        display = f"{guru['nama']} - Kelas {guru['kelas']}"
        if guru['telegram_id']:
            display += " ✅"
        keyboard.append([InlineKeyboardButton(display, callback_data=f"guru_{guru['id']}")])
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "Pilih Guru:",
        reply_markup=reply_markup
    )
    
    return SELECT_DEVICE

async def link_guru_finish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Finish link guru"""
    query = update.callback_query
    await query.answer()
    
    guru_id = query.data.replace("guru_", "")
    murid_id = context.user_data['selected_murid']
    
    success = link_murid_to_guru(murid_id, guru_id)
    
    if success:
        murid = get_murid_by_id(murid_id)
        guru = get_guru_by_id(guru_id)
        await query.edit_message_text(
            f"✅ Berhasil menghubungkan!\n\n"
            f"Murid: {murid['nama']}\n"
            f"Guru: {guru['nama']}"
        )
    else:
        await query.edit_message_text("❌ Gagal menghubungkan!")
    
    return ConversationHandler.END

async def cancel_setup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel setup"""
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("Setup dibatalkan.")
    return ConversationHandler.END
