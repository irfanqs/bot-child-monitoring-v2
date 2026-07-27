from asyncio.log import logger
from telegram import Update, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database import get_session, Teacher, Parent, Child

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /start"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    try:
        # Cek apakah user sudah terdaftar
        teacher = session.query(Teacher).filter_by(telegram_id=telegram_id).first()
        parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
        
        if teacher or parent:
            role = "Guru" if teacher else "Orang Tua"
            name = teacher.name if teacher else parent.name
            
            try:
                await update.message.reply_text(
                    f"✅ Anda sudah terdaftar sebagai {role}!\n\n"
                    f"Nama: {name}\n\n"
                    f"Gunakan /status untuk melihat informasi lengkap atau "
                    f"/reset untuk mendaftar ulang."
                )
            except Exception as e:
                print(f"❌ Error sending message: {e}")
                # Retry dengan pesan lebih sederhana
                await update.message.reply_text(
                    f"Anda sudah terdaftar sebagai {role}: {name}\n"
                    f"Gunakan /status atau /reset"
                )
            return
        
        # User belum terdaftar, tampilkan pilihan role
        keyboard = [
            [InlineKeyboardButton("👨‍👩‍👧 Orang Tua", callback_data="role_parent")],
            [InlineKeyboardButton("👨‍🏫 Guru", callback_data="role_teacher")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        try:
            await update.message.reply_text(
                "Selamat datang di Nino - Bot Monitoring Anak! 🎓\n\n"
                "Silakan pilih role Anda:",
                reply_markup=reply_markup
            )
        except Exception as e:
            print(f"❌ Error sending message: {e}")
            # Retry tanpa emoji
            await update.message.reply_text(
                "Selamat datang!\nSilakan pilih role Anda:",
                reply_markup=reply_markup
            )
            
    except Exception as e:
        print(f"❌ Error in start handler: {e}")
        import traceback
        traceback.print_exc()
        
        try:
            await update.message.reply_text(
                "Maaf, terjadi kesalahan. Silakan coba lagi dengan /start"
            )
        except:
            pass
            
    finally:
        session.close()

async def role_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk pemilihan role (callback dari inline keyboard)"""
    logger.warning("ROLE_SELECTION DIPANGGIL!")
    query = update.callback_query
    await query.answer()
    logger.warning(f"DATA CALLBACK: {query.data}")
    
    # query = update.callback_query
    # await query.answer()
    
    callback_data = query.data
    session = get_session()
    
    if callback_data == "role_parent":
        context.user_data['role'] = 'parent'
        role_name = "Orang Tua"
        # Ambil list orang tua yang belum registrasi
        data_list = session.query(Parent).filter_by(telegram_id=None).all()
    elif callback_data == "role_teacher":
        context.user_data['role'] = 'teacher'
        role_name = "Guru"
        # Ambil list guru yang belum registrasi
        data_list = session.query(Teacher).filter_by(telegram_id=None).all()
    else:
        await query.edit_message_text("Pilihan tidak valid.")
        session.close()
        return  # Tidak perlu return state lagi
    
    # Buat inline keyboard dengan daftar nama
    keyboard = []
    for person in data_list:
        callback_key = f"select_{context.user_data['role']}_{person.id}"
        keyboard.append([InlineKeyboardButton(person.name, callback_data=callback_key)])
    
    # Tambahkan tombol Kembali di bawah
    keyboard.append([InlineKeyboardButton("« Kembali ke Pilihan Role", callback_data="back_to_role")])
    
    session.close()
    
    if not keyboard:
        await query.edit_message_text(
            f"Maaf, semua akun {role_name} sudah terdaftar.\n"
            "Hubungi admin untuk informasi lebih lanjut."
        )
        return  # Tidak perlu return state lagi
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        f"Anda memilih sebagai {role_name}.\n"
        f"Silakan pilih nama Anda dari daftar:\n",
        reply_markup=reply_markup
    )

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
        return  # Tidak perlu return state lagi
    
    role = parts[1]
    person_id = int(parts[2])  # Database ID
    
    session = get_session()
    
    try:
        # Set telegram ID berdasarkan role
        if role == 'parent':
            person = session.query(Parent).filter_by(id=person_id).first()
            if person:
                person.telegram_id = telegram_id
                session.commit()
                
                # Refresh untuk mendapatkan relasi terbaru
                session.refresh(person)
                
                role_text = "Orang Tua"
                
                # Tampilkan mapping anak
                if person.child:
                    child_info = f"\n\n👶 Anak Anda:\n   • {person.child.name}"
                    if person.child.teacher:
                        child_info += f"\n   • Guru Kelas: {person.child.teacher.name}"
                else:
                    child_info = "\n\n⚠️ Belum ada anak yang terhubung.\n   Hubungi admin untuk setup relasi."
                
                next_step = f"{child_info}\n\n📌 Langkah Selanjutnya:\n   • /track_jemput - Mulai tracking lokasi penjemputan\n   • /status - Cek informasi lengkap\n   • /help - Lihat daftar perintah\n   • /reset - Reset registrasi jika ada kesalahan"
            
        elif role == 'teacher':
            person = session.query(Teacher).filter_by(id=person_id).first()
            if person:
                person.telegram_id = telegram_id
                session.commit()
                
                # Refresh untuk mendapatkan relasi terbaru
                session.refresh(person)
                
                role_text = "Guru"
                
                # Tampilkan mapping murid
                if person.children:
                    student_list = "\n".join([f"   • {child.name}" for child in person.children])
                    students_info = f"\n\n👶 Murid Anda ({len(person.children)} orang):\n{student_list}"
                else:
                    students_info = "\n\n⚠️ Belum ada murid yang terhubung.\n   Hubungi admin untuk setup relasi."
                
                next_step = f"{students_info}\n\n📌 Gunakan /my_students untuk melihat detail murid."
        else:
            await query.edit_message_text("Role tidak valid.")
            session.close()
            return  # Tidak perlu return state lagi
        
        if person:
            info_text = f"✅ Registrasi Berhasil!\n\nNama: {person.name}\nRole: {role_text}\n{next_step}"
            await query.edit_message_text(info_text)
        else:
            await query.edit_message_text("❌ Terjadi kesalahan saat registrasi.")
            
    except Exception as e:
        session.rollback()
        await query.edit_message_text(f"❌ Error: {str(e)}")
    finally:
        session.close()

async def back_to_role(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk tombol kembali ke pilihan role"""
    query = update.callback_query
    await query.answer()
    
    # Tampilkan kembali pilihan role (HANYA Orang Tua dan Guru)
    keyboard = [
        [InlineKeyboardButton("👨‍👩‍👧 Orang Tua", callback_data="role_parent")],
        [InlineKeyboardButton("👨‍🏫 Guru", callback_data="role_teacher")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await query.edit_message_text(
        "Selamat datang di Nino - Bot Monitoring Anak! 🎓\n\n",
        "Untuk memulai, silakan pilih peran Anda:\n\n",
        reply_markup=reply_markup
    )

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk membatalkan conversation"""
    await update.message.reply_text(
        "Proses registrasi dibatalkan. Gunakan /start untuk memulai kembali.",
        reply_markup=ReplyKeyboardRemove()
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /help"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    teacher = session.query(Teacher).filter_by(telegram_id=telegram_id).first()
    parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
    child = session.query(Child).filter_by(telegram_id=telegram_id).first()
    
    session.close()
    
    if not (teacher or parent or child):
        await update.message.reply_text(
            "Anda belum terdaftar. Gunakan /start untuk memulai registrasi."
        )
        return
    
    help_text = "📋 Daftar Perintah:\n\n/start - Memulai bot\n/help - Bantuan\n/status - Cek status\n/reset - Reset registrasi (jika salah daftar)"
    await update.message.reply_text(help_text)

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /status"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    teacher = session.query(Teacher).filter_by(telegram_id=telegram_id).first()
    parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
    child = session.query(Child).filter_by(telegram_id=telegram_id).first()
    
    if teacher:
        student_count = len(teacher.children) if teacher.children else 0
        status_text = f"👤 Status Akun\n\nNama: {teacher.name}\nRole: GURU\nTelegram ID: {telegram_id}\nJumlah Murid: {student_count}"
        
    elif parent:
        child_info = f"\n✅ Anak: {parent.child.name}" if parent.child else "\n⚠️ Anak: Belum terhubung"
        status_text = f"👤 Status Akun\n\nNama: {parent.name}\nRole: ORANG TUA\nTelegram ID: {telegram_id}{child_info}"
        
    elif child:
        parent_info = f"\n✅ Orang Tua: {child.parent.name}" if child.parent else "\n⚠️ Orang Tua: Belum terhubung"
        teacher_info = f"\n✅ Guru: {child.teacher.name}" if child.teacher else "\n⚠️ Guru: Belum terhubung"
        status_text = f"👤 Status Akun\n\nNama: {child.name}\nRole: MURID\nTelegram ID: {telegram_id}{parent_info}{teacher_info}"
        
    else:
        await update.message.reply_text(
            "Anda belum terdaftar. Gunakan /start untuk memulai registrasi."
        )
        session.close()
        return
    
    session.close()
    await update.message.reply_text(status_text)

async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk command /reset - Hapus registrasi user jika salah daftar"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    # Cari user di semua tabel
    teacher = session.query(Teacher).filter_by(telegram_id=telegram_id).first()
    parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
    child = session.query(Child).filter_by(telegram_id=telegram_id).first()
    
    if not (teacher or parent or child):
        await update.message.reply_text(
            "❌ Anda belum terdaftar.\n\nGunakan /start untuk memulai registrasi."
        )
        session.close()
        return
    
    # Buat inline keyboard konfirmasi
    keyboard = [
        [InlineKeyboardButton("✅ Ya, Reset Registrasi Saya", callback_data="confirm_reset_yes")],
        [InlineKeyboardButton("❌ Tidak, Batalkan", callback_data="confirm_reset_no")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if teacher:
        user_info = f"Nama: {teacher.name}\nRole: GURU"
    elif parent:
        user_info = f"Nama: {parent.name}\nRole: ORANG TUA"
    elif child:
        user_info = f"Nama: {child.name}\nRole: MURID"
    
    session.close()
    
    await update.message.reply_text(
        f"⚠️ KONFIRMASI RESET REGISTRASI\n\n"
        f"{user_info}\n\n"
        f"Apakah Anda yakin ingin menghapus Telegram ID dari registrasi ini?\n"
        f"Setelah di-reset, Anda bisa mendaftar ulang dengan Telegram ID yang benar.\n\n"
        f"✅ CATATAN: Relasi dengan murid/orang tua/guru/device TETAP TERSIMPAN (tidak dihapus).",
        reply_markup=reply_markup
    )

async def reset_confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk konfirmasi reset (callback dari inline keyboard)"""
    query = update.callback_query
    await query.answer()
    
    callback_data = query.data
    telegram_id = str(update.effective_user.id)
    
    if callback_data == "confirm_reset_no":
        await query.edit_message_text(
            "✅ Reset dibatalkan.\n\nRegistrasi Anda tetap tersimpan."
        )
        return
    
    if callback_data == "confirm_reset_yes":
        session = get_session()
        
        try:
            # Cari dan reset telegram_id SAJA (relasi tetap dipertahankan!)
            teacher = session.query(Teacher).filter_by(telegram_id=telegram_id).first()
            parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
            child = session.query(Child).filter_by(telegram_id=telegram_id).first()
            
            if teacher:
                user_name = teacher.name
                user_role = "GURU"
                # HANYA reset telegram_id, relasi dengan murid TETAP ADA
                teacher.telegram_id = None
                
            elif parent:
                user_name = parent.name
                user_role = "ORANG TUA"
                # HANYA reset telegram_id, relasi dengan anak TETAP ADA
                parent.telegram_id = None
                
            elif child:
                user_name = child.name
                user_role = "MURID"
                # HANYA reset telegram_id, relasi TETAP ADA (parent, teacher, device)
                child.telegram_id = None
            
            session.commit()
            
            await query.edit_message_text(
                f"✅ RESET BERHASIL!\n\n"
                f"Nama: {user_name}\n"
                f"Role: {user_role}\n\n"
                f"Telegram ID telah dihapus dari sistem.\n"
                f"✅ Relasi dengan murid/orang tua/guru/device TETAP TERSIMPAN.\n\n"
                f"Gunakan /start untuk mendaftar ulang dengan Telegram ID yang benar."
            )
            
        except Exception as e:
            session.rollback()
            await query.edit_message_text(f"❌ Error saat reset: {str(e)}")
        finally:
            session.close()
