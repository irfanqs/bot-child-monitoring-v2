import logging
from telegram.ext import (
    Application, 
    CommandHandler, 
    MessageHandler, 
    ConversationHandler,
    CallbackQueryHandler,
    filters
)

from config import (
    TELEGRAM_BOT_TOKEN,
    ROLE_SELECTION, NAME_INPUT, CHILD_CONNECT, 
    DEVICE_ID_INPUT, TEACHER_CONNECT
)
from database import init_db

# Import handlers
from handlers.common import (
    start, role_selection, name_input, back_to_role,
    cancel, help_command, status_command,
    reset_command, reset_confirmation
)
from handlers.parent import (
    register_child, connect_child,
    register_device, receive_device_id,
    device_status, send_pickup_notification,
    connect_teacher_start, connect_teacher_finish,
    start_location_sharing, stop_location_sharing, handle_location_update,
    pickup_confirmation_callback
)
from handlers.teacher import (
    my_students, broadcast_message_start, 
    broadcast_message_send, add_student_start, 
    add_student_finish
)

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.DEBUG
)
logger = logging.getLogger(__name__)

def main():
    """Main function untuk menjalankan bot"""
    
    # Inisialisasi database
    print("🔧 Initializing database...")
    init_db()
    
    # Buat application
    print("🤖 Starting bot...")
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Conversation handler untuk registrasi awal
    # registration_conv = ConversationHandler(
    #     entry_points=[CommandHandler('start', start)],
    #     states={
    #         ROLE_SELECTION: [
    #             CallbackQueryHandler(role_selection, pattern="^role_")
    #         ],
    #         NAME_INPUT: [
    #             MessageHandler(filters.TEXT & ~filters.COMMAND, name_input)
    #         ],
    #     },
    #     fallbacks=[CommandHandler('cancel', cancel)],
    #     per_message=False,
    # )
    
    # Conversation handler untuk register child (parent)
    register_child_conv = ConversationHandler(
        entry_points=[CommandHandler('register_child', register_child)],
        states={
            CHILD_CONNECT: [MessageHandler(filters.TEXT & ~filters.COMMAND, connect_child)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    
    # Conversation handler untuk register device (parent)
    register_device_conv = ConversationHandler(
        entry_points=[CommandHandler('register_device', register_device)],
        states={
            DEVICE_ID_INPUT: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_device_id)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    
    # Conversation handler untuk connect teacher (parent)
    connect_teacher_conv = ConversationHandler(
        entry_points=[CommandHandler('connect_teacher', connect_teacher_start)],
        states={
            TEACHER_CONNECT: [MessageHandler(filters.TEXT & ~filters.COMMAND, connect_teacher_finish)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    
    # Conversation handler untuk broadcast (teacher)
    broadcast_conv = ConversationHandler(
        entry_points=[CommandHandler('broadcast', broadcast_message_start)],
        states={
            1: [MessageHandler(filters.TEXT & ~filters.COMMAND, broadcast_message_send)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    
    # Conversation handler untuk add student (teacher)
    add_student_conv = ConversationHandler(
        entry_points=[CommandHandler('add_student', add_student_start)],
        states={
            1: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_student_finish)],
        },
        fallbacks=[CommandHandler('cancel', cancel)]
    )
    
    # Daftarkan semua handlers
    # PENTING: Handler yang lebih spesifik harus di atas!
    
    # 1. Callback handlers standalone (harus paling atas!)
    application.add_handler(CallbackQueryHandler(reset_confirmation, pattern="^confirm_reset_"))
    application.add_handler(CallbackQueryHandler(back_to_role, pattern="^back_to_role$"))
    application.add_handler(CallbackQueryHandler(pickup_confirmation_callback, pattern="^pickup_"))
    
    # 2. Conversation handlers
    # Handler untuk registrasi awal TANPA ConversationHandler
    application.add_handler(CommandHandler('start', start))
    application.add_handler(CallbackQueryHandler(role_selection, pattern=r"^role_"))
    application.add_handler(CallbackQueryHandler(name_input, pattern=r"^select_"))
    application.add_handler(register_child_conv)
    application.add_handler(register_device_conv)
    application.add_handler(connect_teacher_conv)
    application.add_handler(broadcast_conv)
    application.add_handler(add_student_conv)
    
    # 3. Command handlers
    application.add_handler(CommandHandler('help', help_command))
    application.add_handler(CommandHandler('status', status_command))
    application.add_handler(CommandHandler('reset', reset_command))
    application.add_handler(CommandHandler('device_status', device_status))
    application.add_handler(CommandHandler('send_pickup', send_pickup_notification))
    application.add_handler(CommandHandler('my_students', my_students))
    
    # 4. Location tracking handlers
    application.add_handler(CommandHandler('track_jemput', start_location_sharing))
    application.add_handler(CommandHandler('stop_tracking', stop_location_sharing))
    application.add_handler(MessageHandler(filters.LOCATION, handle_location_update))
    
    # Start bot
    print("✅ Bot is running!")
    print("Press Ctrl+C to stop")
    
    application.run_polling()

if __name__ == '__main__':
    main()