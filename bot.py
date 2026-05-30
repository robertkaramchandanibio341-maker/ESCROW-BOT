import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from database import init_db
from handlers import router

# Enable logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Initialize bot and dispatcher
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

async def main():
    # Initialize database
    init_db()
    print("=" * 50)
    print("🤝 VENOM X ESCROW BOT STARTED 🤝")
    print("=" * 50)
    print(f"Bot Token: {BOT_TOKEN[:10]}...")
    print("Bot is running... Press Ctrl+C to stop")
    print("=" * 50)
    
    # Include all handlers
    dp.include_router(router)
    
    # Start polling
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n❌ Bot stopped by user")
    except Exception as e:
        print(f"\n❌ Error: {e}")