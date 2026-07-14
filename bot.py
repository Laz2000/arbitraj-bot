import os
import asyncio
import ccxt.async_support as ccxt
import requests

# Server muhitidan maxfiy kalitlarni o'qib olish
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Birjalarni xavfsiz sozlash
mexc = ccxt.mexc({
    'apiKey': os.getenv("MEXC_API_KEY"),
    'secret': os.getenv("MEXC_SECRET_KEY"),
})

bitget = ccxt.bitget({
    'apiKey': os.getenv("BITGET_API_KEY"),
    'secret': os.getenv("BITGET_SECRET_KEY"),
    'password': os.getenv("BITGET_PASSPHRASE"),
})

# Skaner qiladigan asosiy koinlarimiz (Bozorda eng faollari)
COINS = ['LTC', 'XRP', 'EOS', 'ADA', 'DOT', 'TRX', 'SOL', 'AVAX']

def send_telegram(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {"chat_id": CHAT_ID, "text": message, "parse_mode": "Markdown"}
    try:
        requests.post(url, json=payload)
    except Exception as e:
        print(f"Telegram xatolik: {e}")

async def start_scanning():
    print("Skaner ishga tushdi...")
    send_telegram("🚀 *Sarvar Assistent Bot* muvaffaqiyatli ishga tushdi! Bitget <-> MEXC skanerlanmoqda...")
    
    while True:
        for coin in COINS:
            try:
                # 1. MEXC Spot narxini tekshirish
                mexc_ticker = await mexc.fetch_ticker(f'{coin}/USDT')
                mexc_price = mexc_ticker['last']

                # 2. Bitget Fyuchers (Short uchun) narxini tekshirish
                bitget_ticker = await bitget.fetch_ticker(f'{coin}/USDT:USDT')
                bitget_price = bitget_ticker['last']

                if mexc_price and bitget_price:
                    # Spred (Narx farqi foizi) hisoblash
                    spread = ((bitget_price - mexc_price) / mexc_price) * 100

                    # Agar spred 0.7% dan yuqori bo'lsa (Komissiyalardan tashqari sof foyda)
                    if spread >= 0.7:
                        msg = (
                            f"🔔 *YANGI SPRED ANIQLANDI!*\n\n"
                            f"🪙 Koin: #{coin}\n"
                            f"📊 Sof Spred: *{spread:.2f}%*\n"
                            f"📥 MEXC (Spot sotib olish): ${mexc_price}\n"
                            f"📤 Bitget (Futures Short ochish): ${bitget_price}\n\n"
                            f"💡 _Vaziyatni qulflash uchun buyruq tayyor!_"
                        )
                        send_telegram(msg)
                        await asyncio.sleep(5) # Ketma-ket xabar yubormaslik uchun

            except Exception as e:
                # Birja API vaqtinchalik uzilsa xatolikni o'tkazib yuborish
                pass
        
        await asyncio.sleep(3) # Har 3 soniyada bir bozorni qayta tekshiradi

if __name__ == "__main__":
    asyncio.run(start_scanning())
  
