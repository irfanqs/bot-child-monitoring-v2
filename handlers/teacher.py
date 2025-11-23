from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from database import get_session, Teacher, Child

async def my_students(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk melihat daftar murid"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    teacher = session.query(Teacher).filter_by(telegram_id=telegram_id).first()
    
    if not teacher:
        await update.message.reply_text("Anda belum terdaftar sebagai guru.")
        session.close()
        return
    
    if not teacher.children:
        await update.message.reply_text(
            "Anda belum memiliki murid terdaftar.\n"
            "Minta orang tua untuk menghubungkan anak mereka dengan Anda menggunakan /connect_teacher"
        )
        session.close()
        return
    
    students_text = f"👨‍🏫 Daftar Murid ({len(teacher.children)} murid)\n\n"
    
    for i, child in enumerate(teacher.children, 1):
        students_text += f"{i}. {child.name}\n"
        
        if child.parent:
            students_text += f"   Orang Tua: {child.parent.name}\n"
        
        if child.iot_device:
            students_text += f"   Device: ✅ Terdaftar\n"
        else:
            students_text += f"   Device: ⚠️ Belum terdaftar\n"
        
        students_text += "\n"
    
    await update.message.reply_text(students_text)
    session.close()

async def broadcast_message_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk memulai broadcast message"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    teacher = session.query(Teacher).filter_by(telegram_id=telegram_id).first()
    
    if not teacher:
        await update.message.reply_text("Anda belum terdaftar sebagai guru.")
        session.close()
        return ConversationHandler.END
    
    if not teacher.children:
        await update.message.reply_text("Anda belum memiliki murid untuk dikirim pesan.")
        session.close()
        return ConversationHandler.END
    
    await update.message.reply_text(
        f"📢 Broadcast Message\n\n"
        f"Pesan akan dikirim ke {len(teacher.children)} orang tua murid.\n\n"
        f"Ketik pesan yang ingin Anda kirim:"
    )
    
    session.close()
    return 1  # State untuk menerima pesan

async def broadcast_message_send(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk mengirim broadcast message"""
    message = update.message.text
    telegram_id = str(update.effective_user.id)
    
    session = get_session()
    teacher = session.query(Teacher).filter_by(telegram_id=telegram_id).first()
    
    success_count = 0
    fail_count = 0
    
    broadcast_text = f"📢 Pesan dari Guru {teacher.name}:\n\n{message}"
    
    for child in teacher.children:
        if child.parent and child.parent.telegram_id:
            try:
                await context.bot.send_message(
                    chat_id=child.parent.telegram_id,
                    text=broadcast_text
                )
                success_count += 1
            except Exception as e:
                print(f"Error sending to parent {child.parent.telegram_id}: {e}")
                fail_count += 1
    
    await update.message.reply_text(
        f"✅ Broadcast selesai!\n\n"
        f"Berhasil: {success_count}\n"
        f"Gagal: {fail_count}"
    )
    
    session.close()
    return ConversationHandler.END

async def add_student_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk menambah murid manual"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    teacher = session.query(Teacher).filter_by(telegram_id=telegram_id).first()
    
    if not teacher:
        await update.message.reply_text("Anda belum terdaftar sebagai guru.")
        session.close()
        return ConversationHandler.END
    
    await update.message.reply_text(
        "Masukkan Telegram ID anak/murid:\n\n"
        "Minta anak untuk:\n"
        "1. Registrasi dengan /start\n"
        "2. Buka @userinfobot untuk mendapatkan ID\n"
        "3. Berikan ID tersebut kepada Anda"
    )
    
    session.close()
    return 1

async def add_student_finish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk menyelesaikan penambahan murid"""
    child_telegram_id = update.message.text.strip()
    teacher_telegram_id = str(update.effective_user.id)
    
    session = get_session()
    
    try:
        teacher = session.query(Teacher).filter_by(telegram_id=teacher_telegram_id).first()
        child = session.query(Child).filter_by(telegram_id=child_telegram_id).first()
        
        if not child:
            await update.message.reply_text(
                "❌ Anak dengan Telegram ID tersebut belum terdaftar.\n"
                "Minta anak untuk registrasi terlebih dahulu dengan /start"
            )
            session.close()
            return ConversationHandler.END
        
        if child.teacher:
            await update.message.reply_text(
                f"❌ Anak ini sudah terhubung dengan guru: {child.teacher.name}"
            )
            session.close()
            return ConversationHandler.END
        
        # Hubungkan anak dengan guru
        child.teacher = teacher
        session.commit()
        
        parent_info = f"\nOrang Tua: {child.parent.name}" if child.parent else ""
        
        await update.message.reply_text(
            f"✅ Berhasil menambahkan murid!\n\n"
            f"Nama: {child.name}{parent_info}"
        )
        
        # Kirim notifikasi ke anak
        await context.bot.send_message(
            chat_id=child_telegram_id,
            text=f"✅ Guru Anda ({teacher.name}) telah terhubung dengan akun Anda!"
        )
        
        # Kirim notifikasi ke orang tua jika ada
        if child.parent and child.parent.telegram_id:
            await context.bot.send_message(
                chat_id=child.parent.telegram_id,
                text=f"✅ Guru ({teacher.name}) telah terhubung dengan anak Anda ({child.name})!"
            )
        
    except Exception as e:
        session.rollback()
        await update.message.reply_text(f"❌ Terjadi kesalahan: {str(e)}")
    finally:
        session.close()
    
    return ConversationHandler.END