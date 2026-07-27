from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from database import get_session, Parent, Child, Teacher, IoTDevice, SessionLocal
from antares_api import antares_api
from config import (
    CHILD_CONNECT, DEVICE_ID_INPUT, TEACHER_CONNECT,
    SCHOOL_LATITUDE, SCHOOL_LONGITUDE, PROXIMITY_RADIUS_KM
)
from math import radians, sin, cos, sqrt, atan2
import asyncio

def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Hitung jarak antara 2 koordinat GPS menggunakan Haversine formula
    
    Args:
        lat1, lon1: Koordinat lokasi 1
        lat2, lon2: Koordinat lokasi 2
    
    Returns:
        Jarak dalam kilometer
    """
    # Radius bumi dalam km
    R = 6371.0
    
    # Konversi ke radian
    lat1_rad = radians(lat1)
    lon1_rad = radians(lon1)
    lat2_rad = radians(lat2)
    lon2_rad = radians(lon2)
    
    # Haversine formula
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    a = sin(dlat/2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    
    distance_km = R * c
    return distance_km

def send_parent_nearby(device_id):
    """
    Kirim notifikasi ke device bahwa orang tua sudah dekat
    
    Args:
        device_id: ID device ESP32
    
    Returns:
        True jika berhasil, False jika gagal
    """
    return antares_api.send_parent_nearby(device_id)

async def register_child(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk mendaftarkan anak"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
    
    if not parent:
        await update.message.reply_text("Anda belum terdaftar sebagai orang tua. Gunakan /start")
        session.close()
        return ConversationHandler.END
    
    if parent.child:
        await update.message.reply_text(
            f"Anda sudah memiliki anak terdaftar: {parent.child.name}\n"
            f"Saat ini hanya mendukung 1 anak per orang tua."
        )
        session.close()
        return ConversationHandler.END
    
    await update.message.reply_text(
        "Masukkan Telegram ID anak Anda:\n\n"
        "Cara mendapatkan Telegram ID:\n"
        "1. Minta anak membuka bot @userinfobot\n"
        "2. Bot akan memberikan ID mereka\n"
        "3. Masukkan ID tersebut di sini"
    )
    
    session.close()
    return CHILD_CONNECT

async def connect_child(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk menghubungkan anak dengan orang tua"""
    child_telegram_id = update.message.text.strip()
    parent_telegram_id = str(update.effective_user.id)
    
    session = get_session()
    
    try:
        parent = session.query(Parent).filter_by(telegram_id=parent_telegram_id).first()
        child = session.query(Child).filter_by(telegram_id=child_telegram_id).first()
        
        if not child:
            await update.message.reply_text(
                "❌ Anak dengan Telegram ID tersebut belum terdaftar.\n"
                "Minta anak untuk registrasi terlebih dahulu dengan /start"
            )
            session.close()
            return ConversationHandler.END
        
        if child.parent:
            await update.message.reply_text(
                "❌ Anak ini sudah terhubung dengan orang tua lain."
            )
            session.close()
            return ConversationHandler.END
        
        # Hubungkan anak dengan orang tua
        child.parent = parent
        session.commit()
        
        await update.message.reply_text(
            f"✅ Berhasil terhubung dengan anak!\n\n"
            f"Nama Anak: {child.name}\n"
            f"Telegram ID: {child_telegram_id}\n\n"
            f"📌 Langkah Selanjutnya:\n"
            f"   • /register_device - Daftarkan alat IoT\n"
            f"   • /track_jemput - Mulai tracking lokasi penjemputan\n"
            f"   • /help - Lihat bantuan lengkap"
        )
        
        # Kirim notifikasi ke anak
        await context.bot.send_message(
            chat_id=child_telegram_id,
            text=f"✅ Orang tua Anda ({parent.name}) telah terhubung dengan akun Anda!"
        )
        
    except Exception as e:
        session.rollback()
        await update.message.reply_text(f"❌ Terjadi kesalahan: {str(e)}")
    finally:
        session.close()
    
    return ConversationHandler.END

async def register_device(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk mendaftarkan device IoT"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
    
    if not parent:
        await update.message.reply_text("Anda belum terdaftar sebagai orang tua.")
        session.close()
        return ConversationHandler.END
    
    if not parent.child:
        await update.message.reply_text(
            "Anda belum mendaftarkan anak. Gunakan /register_child terlebih dahulu."
        )
        session.close()
        return ConversationHandler.END
    
    if parent.child.iot_device:
        await update.message.reply_text(
            f"Anak Anda sudah terhubung dengan device:\n"
            f"Device: {parent.child.iot_device.device_name}\n"
            f"Device ID: {parent.child.iot_device.device_id}"
        )
        session.close()
        return ConversationHandler.END
    
    await update.message.reply_text(
        "📱 Pendaftaran Alat IoT\n\n"
        "Masukkan Device ID dari alat IoT Anda.\n"
        "Device ID biasanya tertera di alat atau dashboard Antares Anda."
    )
    
    session.close()
    return DEVICE_ID_INPUT

async def receive_device_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk menerima dan memvalidasi Device ID"""
    device_id = update.message.text.strip()
    telegram_id = str(update.effective_user.id)
    
    await update.message.reply_text("⏳ Memvalidasi Device ID...")
    
    # Validasi device di Antares
    is_valid = antares_api.validate_device(device_id)
    
    if not is_valid:
        await update.message.reply_text(
            "❌ Device ID tidak valid atau tidak ditemukan di Antares.\n"
            "Pastikan:\n"
            "1. Device sudah dibuat di dashboard Antares\n"
            "2. Device ID ditulis dengan benar\n"
            "3. Access key Antares sudah benar\n\n"
            "Silakan coba lagi dengan /register_device"
        )
        return ConversationHandler.END
    
    session = get_session()
    
    try:
        parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
        
        # Cek apakah device sudah terdaftar
        existing_device = session.query(IoTDevice).filter_by(device_id=device_id).first()
        
        if existing_device and existing_device.child:
            await update.message.reply_text(
                "❌ Device ini sudah terdaftar untuk anak lain.\n"
                "Setiap device hanya dapat terhubung ke 1 anak."
            )
            session.close()
            return ConversationHandler.END
        
        # Daftarkan atau update device
        if existing_device:
            device = existing_device
            device.is_active = True
        else:
            device = IoTDevice(
                device_id=device_id,
                device_name=f"Smart Badge - {parent.child.name}"
            )
            session.add(device)
        
        # Hubungkan device dengan anak
        parent.child.iot_device = device
        session.commit()
        
        await update.message.reply_text(
            f"✅ Device berhasil didaftarkan!\n\n"
            f"Anak: {parent.child.name}\n"
            f"Device ID: {device_id}\n"
            f"Device Name: {device.device_name}\n\n"
            f"🎉 Registrasi Lengkap!\n\n"
            f"📌 Perintah yang Tersedia:\n"
            f"   • /track_jemput - Mulai tracking lokasi penjemputan\n"
            f"   • /device_status - Cek status device\n"
            f"   • /send_pickup - Kirim notifikasi jemput ke anak\n"
            f"   • /help - Lihat daftar perintah lengkap"
        )
        
        # Kirim notifikasi ke anak jika punya telegram
        if parent.child.telegram_id:
            await context.bot.send_message(
                chat_id=parent.child.telegram_id,
                text=f"📱 Alat IoT telah didaftarkan untuk Anda!\n"
                     f"Device: {device.device_name}"
            )
        
    except Exception as e:
        session.rollback()
        await update.message.reply_text(f"❌ Terjadi kesalahan: {str(e)}")
    finally:
        session.close()
    
    return ConversationHandler.END

async def device_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk cek status device IoT"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
    
    if not parent or not parent.child:
        await update.message.reply_text("Anda belum memiliki anak terdaftar.")
        session.close()
        return
    
    if not parent.child.iot_device:
        await update.message.reply_text(
            "Anak Anda belum memiliki device IoT terdaftar.\n"
            "Gunakan /register_device untuk mendaftarkan."
        )
        session.close()
        return
    
    device = parent.child.iot_device
    
    # Ambil data terbaru dari Antares
    latest_data = antares_api.get_latest_data(device.device_id)
    
    status_text = f"📱 Status Device IoT\n\n"
    status_text += f"Anak: {parent.child.name}\n"
    status_text += f"Device: {device.device_name}\n"
    status_text += f"Device ID: {device.device_id}\n"
    status_text += f"Status: {'🟢 Aktif' if device.is_active else '🔴 Tidak Aktif'}\n\n"
    
    if latest_data:
        status_text += "📊 Data Terbaru:\n"
        status_text += f"```\n{latest_data}\n```"
    else:
        status_text += "⚠️ Tidak ada data terbaru dari device"
    
    await update.message.reply_text(status_text, parse_mode='Markdown')
    session.close()

async def send_pickup_notification(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk mengirim notifikasi jemput ke anak"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
    
    if not parent or not parent.child:
        await update.message.reply_text("Anda belum memiliki anak terdaftar.")
        session.close()
        return
    
    child = parent.child
    
    # Kirim ke Telegram anak jika ada
    if child.telegram_id:
        try:
            await context.bot.send_message(
                chat_id=child.telegram_id,
                text=f"🚗 Orang tua Anda ({parent.name}) sedang menjemput!\n"
                     f"Bersiaplah di area penjemputan."
            )
        except Exception as e:
            print(f"Error sending to child telegram: {e}")
    
    # Kirim ke device IoT jika ada
    if child.iot_device:
        pickup_data = {
            "type": "pickup_notification",
            "parent_name": parent.name,
            "message": "Orang tua sedang menjemput"
        }
        
        success = antares_api.send_data(child.iot_device.device_id, pickup_data)
        
        if success:
            await update.message.reply_text(
                f"✅ Notifikasi jemput berhasil dikirim!\n\n"
                f"Anak: {child.name}\n"
                f"Device: {child.iot_device.device_name}"
            )
        else:
            await update.message.reply_text(
                "⚠️ Notifikasi telegram terkirim, tapi gagal mengirim ke device IoT.\n"
                "Pastikan device aktif dan terhubung."
            )
    else:
        await update.message.reply_text(
            "✅ Notifikasi telegram terkirim!\n"
            "⚠️ Device IoT belum terdaftar."
        )
    
    session.close()

async def connect_teacher_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk memulai koneksi dengan guru"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
    
    if not parent or not parent.child:
        await update.message.reply_text("Anda belum memiliki anak terdaftar.")
        session.close()
        return ConversationHandler.END
    
    if parent.child.teacher:
        await update.message.reply_text(
            f"Anak Anda sudah terhubung dengan guru: {parent.child.teacher.name}"
        )
        session.close()
        return ConversationHandler.END
    
    await update.message.reply_text(
        "Masukkan Telegram ID guru:\n\n"
        "Minta guru untuk:\n"
        "1. Membuka bot @userinfobot\n"
        "2. Dapatkan ID mereka\n"
        "3. Berikan ID tersebut kepada Anda"
    )
    
    session.close()
    return TEACHER_CONNECT

async def connect_teacher_finish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk menyelesaikan koneksi dengan guru"""
    teacher_telegram_id = update.message.text.strip()
    parent_telegram_id = str(update.effective_user.id)
    
    session = get_session()
    
    try:
        parent = session.query(Parent).filter_by(telegram_id=parent_telegram_id).first()
        teacher = session.query(Teacher).filter_by(telegram_id=teacher_telegram_id).first()
        
        if not teacher:
            await update.message.reply_text(
                "❌ Guru dengan Telegram ID tersebut belum terdaftar.\n"
                "Minta guru untuk registrasi terlebih dahulu dengan /start"
            )
            session.close()
            return ConversationHandler.END
        
        # Hubungkan anak dengan guru
        parent.child.teacher = teacher
        session.commit()
        
        await update.message.reply_text(
            f"✅ Berhasil terhubung dengan guru!\n\n"
            f"Nama Guru: {teacher.name}\n"
            f"Anak: {parent.child.name}"
        )
        
        # Kirim notifikasi ke guru
        await context.bot.send_message(
            chat_id=teacher_telegram_id,
            text=f"✅ Murid baru ditambahkan!\n\n"
                 f"Nama: {parent.child.name}\n"
                 f"Orang Tua: {parent.name}"
        )
        
    except Exception as e:
        session.rollback()
        await update.message.reply_text(f"❌ Terjadi kesalahan: {str(e)}")
    finally:
        session.close()
    
    return ConversationHandler.END


# ==================== LOCATION TRACKING ====================

async def start_location_sharing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start real-time location tracking untuk penjemputan"""
    telegram_id = str(update.effective_user.id)
    session = get_session()
    
    try:
        # Cek apakah user adalah orang tua
        parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
        
        if not parent:
            await update.message.reply_text(
                "❌ Hanya orang tua yang dapat menggunakan fitur tracking penjemputan."
            )
            return
        
        if not parent.child:
            await update.message.reply_text(
                "❌ Anda belum memiliki anak yang terdaftar.\n"
                "Hubungi admin untuk setup relasi."
            )
            return
        
        # Set flag tracking aktif
        context.user_data['tracking_active'] = True
        context.user_data['notified'] = False
        
        await update.message.reply_text(
            "📍 Tracking Lokasi Penjemputan Aktif!\n\n"
            "Silakan share lokasi Anda secara real-time:\n"
            "1. Klik attachment (📎)\n"
            "2. Pilih 'Location'\n"
            "3. Pilih 'Share Live Location'\n"
            "4. Set duration (misalnya 15 menit)\n"
            "5. Tap 'Send'\n\n"
            "Bot akan memberi notifikasi saat Anda sudah dekat dengan sekolah (≤200m).\n\n"
            "Gunakan /stop_tracking untuk menghentikan."
        )
        
    except Exception as e:
        print(f"❌ Error in start_location_sharing: {e}")
        import traceback
        traceback.print_exc()
        
        await update.message.reply_text(
            "Maaf, terjadi kesalahan. Silakan coba lagi."
        )
    finally:
        session.close()

async def stop_location_sharing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handler untuk menghentikan tracking lokasi"""
    if context.user_data.get('tracking_active'):
        context.user_data['tracking_active'] = False
        await update.message.reply_text(
            "🛑 *Tracking lokasi dihentikan*\n\n"
            "Semoga selamat sampai tujuan!.",
            parse_mode='Markdown'
        )
    else:
        await update.message.reply_text(
            "❌ Tracking tidak sedang aktif.\n"
            "Gunakan /track_jemput untuk memulai tracking."
        )

async def handle_location_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle location updates dari orang tua"""
    telegram_id = str(update.effective_user.id)
    
    # Ambil location dari message atau edited_message (untuk live location)
    message = update.message or update.edited_message
    
    if not message or not message.location:
        return
    
    location = message.location
    
    # Cek apakah tracking aktif
    if not context.user_data.get('tracking_active', False):
        return
    
    session = get_session()
    
    try:
        # Cek apakah user adalah orang tua
        parent = session.query(Parent).filter_by(telegram_id=telegram_id).first()
        
        if not parent or not parent.child:
            return
        
        # Hitung jarak ke sekolah
        distance = calculate_distance(
            location.latitude, 
            location.longitude,
            float(SCHOOL_LATITUDE),
            float(SCHOOL_LONGITUDE)
        )
        
        distance_meters = distance * 1000
        
        print(f"📍 Location update from {parent.name}: {distance_meters:.2f}m")
        
        # Jika jarak <= 200m dan belum dinotifikasi
        if distance_meters <= (float(PROXIMITY_RADIUS_KM) * 1000):
            if not context.user_data.get('notified', False):
                # Kirim notifikasi ke ESP32
                if parent.child.iot_device:
                    device_id = parent.child.iot_device.device_id
                    
                    print(f"✅ Parent nearby! Sending notification to device: {device_id}")
                    
                    # Kirim ke Antares
                    success = send_parent_nearby(device_id)
                    
                    if success:
                        # Set flag sudah notifikasi
                        context.user_data['notified'] = True
                        context.user_data['child_name'] = parent.child.name
                        context.user_data['parent_name'] = parent.name
                        context.user_data['teacher_id'] = parent.child.teacher_id if parent.child.teacher else None
                        
                        # Tanya apakah sudah menjemput
                        keyboard = [
                            [InlineKeyboardButton("✅ Ya, sudah", callback_data="pickup_yes")],
                            [InlineKeyboardButton("❌ Belum", callback_data="pickup_no")]
                        ]
                        reply_markup = InlineKeyboardMarkup(keyboard)
                        
                        await message.reply_text(
                            f"✅ ANDA SUDAH DEKAT SEKOLAH!\n\n"
                            f"Jarak: {distance_meters:.0f} meter\n"
                            f"Notifikasi sudah dikirim ke device anak Anda.\n\n"
                            f"Apakah Anda sudah menjemput {parent.child.name}?",
                            reply_markup=reply_markup
                        )
                        
                        # Set timer untuk tanya ulang setiap 2 menit jika belum dijemput
                        context.user_data['ask_pickup_count'] = 0
                    else:
                        await message.reply_text(
                            f"⚠️ Anda sudah dekat ({distance_meters:.0f}m), "
                            f"tapi gagal mengirim notifikasi ke device."
                        )
                else:
                    await message.reply_text(
                        "⚠️ Device IoT belum terdaftar untuk anak Anda."
                    )
        else:
            # Kirim update jarak (tidak terlalu sering) hanya kirim jika perbedaan jarak signifikan
            last_distance = context.user_data.get('last_distance', 0)
            
            if abs(last_distance - distance_meters) > 50:  # Jika berubah >50m
                context.user_data['last_distance'] = distance_meters
                
                await message.reply_text(
                    f"📍 Update Lokasi Penjemputan\n\n"
                    f"Jarak ke sekolah: {distance_meters:.0f} meter\n"
                    f"Status: Dalam perjalanan..."
                )
    
    except Exception as e:
        print(f"❌ Error handling location: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        session.close()


async def pickup_confirmation_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle callback dari tombol Ya/Tidak konfirmasi penjemputan"""
    query = update.callback_query
    await query.answer()
    
    session = SessionLocal()
    try:
        # Dapatkan data dari context
        child_name = context.user_data.get('child_name', 'anak Anda')
        parent_name = context.user_data.get('parent_name', 'Orang Tua')
        teacher_id = context.user_data.get('teacher_id')
        
        # Dapatkan parent dari database
        parent = session.query(Parent).filter_by(telegram_id=str(update.effective_user.id)).first()
        
        if not parent:
            await query.edit_message_text("❌ Data orang tua tidak ditemukan.")
            return
        
        if query.data == "pickup_yes":
            # Orang tua sudah menjemput
            context.user_data['tracking_active'] = False
            context.user_data['notified'] = False
            
            # Kirim konfirmasi ke orang tua
            await query.edit_message_text(
                f"✅ TRACKING SELESAI\n\n"
                f"Terima kasih telah mengonfirmasi penjemputan {child_name}.\n\n"
                f"Semoga selamat sampai tujuan!"
            )
            
            # Kirim notifikasi ke guru
            if teacher_id:
                try:
                    from datetime import datetime
                    pickup_time = datetime.now().strftime("%H:%M, %d %B %Y")
                    
                    await context.bot.send_message(
                        chat_id=teacher_id,
                        text=f"📢 NOTIFIKASI PENJEMPUTAN\n\n"
                             f"👨‍👩‍👧 Orang tua: {parent_name}\n"
                             f"👶 Anak: {child_name}\n"
                             f"🕒 Waktu: {pickup_time}\n\n"
                             f"✅ {child_name} sudah dijemput oleh orang tua."
                    )
                except Exception as e:
                    print(f"❌ Error mengirim notifikasi ke guru: {e}")
        
        elif query.data == "pickup_no":
            # Orang tua belum menjemput
            ask_count = context.user_data.get('ask_pickup_count', 0)
            context.user_data['ask_pickup_count'] = ask_count + 1
            
            # Kirim ulang notifikasi ke device
            if parent.child and parent.child.iot_device:
                from antares_api import AntaresAPI
                antares = AntaresAPI()
                
                try:
                    success = antares.send_parent_nearby(parent.child.iot_device.device_id)
                    
                    if success:
                        # Tanya lagi
                        keyboard = [
                            [InlineKeyboardButton("✅ Ya, sudah", callback_data="pickup_yes")],
                            [InlineKeyboardButton("❌ Belum", callback_data="pickup_no")]
                        ]
                        reply_markup = InlineKeyboardMarkup(keyboard)
                        
                        await query.edit_message_text(
                            f"📢 NOTIFIKASI DIKIRIM ULANG\n\n"
                            f"Notifikasi telah dikirim kembali ke device {child_name}.\n"
                            f"Percobaan ke-{ask_count + 1}\n\n"
                            f"Apakah Anda sudah menjemput {child_name}?",
                            reply_markup=reply_markup
                        )
                    else:
                        await query.edit_message_text(
                            "❌ Gagal mengirim notifikasi ke device.\n"
                            "Silakan coba lagi."
                        )
                except Exception as e:
                    print(f"❌ Error mengirim ulang notifikasi: {e}")
                    await query.edit_message_text(
                        "❌ Terjadi kesalahan saat mengirim notifikasi.\n"
                        "Silakan coba lagi."
                    )
            else:
                await query.edit_message_text(
                    "❌ Device IoT belum terdaftar untuk anak Anda."
                )
    
    except Exception as e:
        print(f"❌ Error dalam pickup confirmation callback: {e}")
        import traceback
        traceback.print_exc()
        await query.edit_message_text("❌ Terjadi kesalahan. Silakan coba lagi.")
    
    finally:
        session.close()