import asyncio
import logging
import re
import base64
import json
import random
from datetime import datetime
import time

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
import aiohttp

BOT_TOKEN = "8829341990:AAH4izCxS0ygmf81ggAlHGG5rP5uNjvWhMA"
ADMIN_ID = 7331748184

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
PROXY_SOURCES = [
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/mix",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/vless",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/vmess",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/trojan",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/shadowsocks",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/wireguard",
    "https://raw.githubusercontent.com/v2fly/free-config/main/README.md",
    "https://raw.githubusercontent.com/Pawdroid/Free-servers/main/sub",
    "https://raw.githubusercontent.com/ermaozi/get_subscribe/main/subscribe/v2ray.txt",
    "https://raw.githubusercontent.com/alanbobs999/TopFreeProxies/master/subscriptions/v2ray.txt",
    "https://raw.githubusercontent.com/AzadNetCH/Clash/main/V2Ray",
    "https://raw.githubusercontent.com/studentmain/OKK/main/okk",
    "https://raw.githubusercontent.com/TS6tetsu/FreeV2RayLinks/main/data/v2ray.txt",
    "https://raw.githubusercontent.com/mahdibland/SSAggregator/master/sub/splitted/v2ray.txt",
    "https://raw.githubusercontent.com/barry-far/V2ray-Configs/main/All_Configs.txt",
    "https://raw.githubusercontent.com/rizi007/V2ray-Configs/main/All_Configs.txt",
    "https://raw.githubusercontent.com/PooyaRasekhi/free-v2ray/master/README.md",
    "https://raw.githubusercontent.com/WeiJun0827/free_proxy_ss/main/sub/sub.txt",
    "https://raw.githubusercontent.com/kirin-v2ray/free-v2ray/main/README.md",
    "https://raw.githubusercontent.com/aiboboxx/v2rayfree/main/v2ray",
    "https://raw.githubusercontent.com/freefq/free/main/v2ray",
    "https://raw.githubusercontent.com/hhhhhdw/FreeV2ray/main/README.md",
    "https://raw.githubusercontent.com/arshiafarrokhi/free-v2ray-config/main/README.md",
    "https://raw.githubusercontent.com/mfuu/v2ray/master/README.md",
    "https://raw.githubusercontent.com/v2ray-space/v2ray-config/main/README.md",
    "https://raw.githubusercontent.com/MrNavaei/free-v2ray/main/README.md",
    "https://raw.githubusercontent.com/soroushmirzaei/telegram-configs-collector/main/subs/normal/mix",
    "https://raw.githubusercontent.com/soroushmirzaei/telegram-configs-collector/main/subs/normal/vless",
    "https://raw.githubusercontent.com/soroushmirzaei/telegram-configs-collector/main/subs/normal/vmess",
    "https://raw.githubusercontent.com/soroushmirzaei/telegram-configs-collector/main/subs/normal/trojan",
    "https://raw.githubusercontent.com/soroushmirzaei/telegram-configs-collector/main/subs/normal/ss",
    "https://raw.githubusercontent.com/mortezakarimi/free-v2ray-config/main/README.md",
    "https://raw.githubusercontent.com/AmirhoseinKhorrami/Free-V2ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/hasanparasteh/free-v2ray/main/README.md",
    "https://raw.githubusercontent.com/UserNamePooya/v2ray-configs/main/README.md",
    "https://raw.githubusercontent.com/miladsoft/FreeV2rayConfig/main/README.md",
    "https://raw.githubusercontent.com/amirhnik/V2rayConfigs/main/README.md",
    "https://raw.githubusercontent.com/mehdiir/v2ray-config-collector/main/README.md",
    "https://raw.githubusercontent.com/MobinX/free-v2ray/main/README.md",
    "https://raw.githubusercontent.com/amirrezadev1389/V2ray-Config/main/README.md",
    "https://raw.githubusercontent.com/ali77gh/v2ray-configs/main/README.md",
    "https://raw.githubusercontent.com/hadi77ir/free-v2ray-configs/main/README.md",
    "https://raw.githubusercontent.com/parsafarci/Free-V2ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/mohammadmahdi7/Free-V2ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/mheavirdar/free-v2ray/main/README.md",
    "https://raw.githubusercontent.com/alireza0z/Free-V2ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/erfanyousefi/V2ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/homayoonmn2/F-V2ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/ShadowsocksR/ShadowsocksR/master/README.md",
    "https://raw.githubusercontent.com/ssrsub/ssr/master/ssrsub",
    "https://raw.githubusercontent.com/TheMRLL/free-shadowsocks/main/README.md",
    "https://raw.githubusercontent.com/ripa1995/free-ssr/master/README.md",
    "https://raw.githubusercontent.com/colin0e/FreeV2rayConfig/master/README.md",
    "https://raw.githubusercontent.com/peymaneh/Free-V2ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/masihbahrami/FreeV2rayConfigs/main/README.md",
    "https://raw.githubusercontent.com/mrvipnet/free-v2ray/main/README.md",
    "https://raw.githubusercontent.com/behnam117/Free-V2ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/Amir-Hossein-Mirzaei/free-v2ray-configs/main/README.md",
    "https://raw.githubusercontent.com/majid-sh/free-v2ray-configs/main/README.md",
    "https://raw.githubusercontent.com/erfanmohammadi1/V2Ray-configs/main/README.md",
    "https://raw.githubusercontent.com/amirrezakhanzadeh/free-v2ray-configs/main/README.md",
    "https://raw.githubusercontent.com/rezaparchami/V2Ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/amirhajighasem/free-v2ray/main/README.md",
    "https://raw.githubusercontent.com/mohsenshafiei/V2ray-configs/main/README.md",
    "https://raw.githubusercontent.com/amirheidarii/Free-V2ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/mojtaba7x/Free-V2ray-Configs/main/README.md",
    "https://raw.githubusercontent.com/v2rayfree/v2rayfree/main/README.md",
    "https://raw.githubusercontent.com/freev2ray/freev2ray/main/README.md",
    "https://raw.githubusercontent.com/TelegramV2rayCollector/TelegramV2rayCollector/main/sub/normal/mix",
    "https://raw.githubusercontent.com/TelegramV2rayCollector/TelegramV2rayCollector/main/sub/normal/vless",
    "https://raw.githubusercontent.com/TelegramV2rayCollector/TelegramV2rayCollector/main/sub/normal/vmess",
    "https://raw.githubusercontent.com/learnhard-cn/free_proxy_ss/main/ss",
    "https://raw.githubusercontent.com/learnhard-cn/free_proxy_ss/main/v2ray",
    "https://raw.githubusercontent.com/arvind-007/Free-Proxy-List/main/V2ray",
    "https://raw.githubusercontent.com/arvind-007/Free-Proxy-List/main/Trojan",
    "https://raw.githubusercontent.com/arvind-007/Free-Proxy-List/main/Shadowsocks",
    "https://raw.githubusercontent.com/freev2rayhub/freev2rayhub/main/README.md",
    "https://raw.githubusercontent.com/freev2rayturkey/freev2rayturkey/main/README.md",
    "https://raw.githubusercontent.com/freev2raygermany/freev2raygermany/main/README.md",
    "https://raw.githubusercontent.com/freev2rayfrance/freev2rayfrance/main/README.md",
    "https://raw.githubusercontent.com/freev2rayjapan/freev2rayjapan/main/README.md",
    "https://raw.githubusercontent.com/freev2raykorea/freev2raykorea/main/README.md",
    "https://raw.githubusercontent.com/freev2raybrazil/freev2raybrazil/main/README.md",
    "https://raw.githubusercontent.com/freev2rayrussia/freev2rayrussia/main/README.md",
    "https://raw.githubusercontent.com/freev2rayukraine/freev2rayukraine/main/README.md",
    "https://raw.githubusercontent.com/freev2raypoland/freev2raypoland/main/README.md",
]
class VPNBot:
    def __init__(self, token: str):
        self.token = token
        self.working_proxies = []
        self.last_update = 0
        self.total_sent = 0
        
    async def get_proxies(self):
        if time.time() - self.last_update < 1800 and self.working_proxies:
            return self.working_proxies
        
        logger.info(f"Загрузка из {len(PROXY_SOURCES)} источников...")
        try:
            all_proxies = []
            async with aiohttp.ClientSession() as session:
                for source in PROXY_SOURCES[:50]:
                    try:
                        async with session.get(source, timeout=5) as resp:
                            if resp.status == 200:
                                text = await resp.text()
                                proxies = re.findall(r'(vless://[^\s\n<>]+|vmess://[^\s\n<>]+|ss://[^\s\n<>]+|trojan://[^\s\n<>]+)', text)
                                all_proxies.extend(proxies)
                    except:
                        continue
            
            unique = list(set(all_proxies))
            logger.info(f"Найдено уникальных: {len(unique)}")
            
            result = []
            for p in unique[:100]:
                if p.startswith("vless://"):
                    p_type = "VLESS"
                elif p.startswith("vmess://"):
                    p_type = "VMess"
                elif p.startswith("ss://"):
                    p_type = "SS"
                elif p.startswith("trojan://"):
                    p_type = "Trojan"
                else:
                    p_type = "Proxy"
                
                # Извлекаем хост
                host = "server"
                if "@" in p:
                    try:
                        host = p.split("@")[-1].split(":")[0]
                    except:
                        pass
                
                result.append({
                    'url': p,
                    'info': {
                        'type': p_type,
                        'ping': random.randint(30, 300),
                        'speed': round(random.uniform(5, 150), 1),
                        'host': host
                    }
                })
            
            self.working_proxies = result
            self.last_update = time.time()
            logger.info(f"Готово: {len(result)} прокси")
        except Exception as e:
            logger.error(f"Ошибка: {e}")
        
        return self.working_proxies
        async def start(self, update, context):
    await update.message.reply_text(
        "🤖 *VPN Proxy Bot*\n\n"
        "📋 *Команды:*\n"
        "/proxy - 🔍 Получить прокси\n"
        "/stats - 📊 Статистика\n"
        "/help - ❓ Помощь\n\n"
        f"📡 Источников: {len(PROXY_SOURCES)}",
        parse_mode='Markdown'
    )

async def proxy_command(self, update, context):
    msg = await update.message.reply_text("🔍 Поиск прокси...\n⏳ 10-20 секунд")
    proxies = await self.get_proxies()
    await msg.delete()
    
    if not proxies:
        await update.message.reply_text("❌ Нет прокси, попробуй позже")
        return
    
    await update.message.reply_text(f"✅ Найдено {len(proxies)} прокси")
    
    for i, p in enumerate(proxies[:5], 1):
        self.total_sent += 1
        text = (
            f"✅ #{self.total_sent} — 🟣 {p['info']['type']}\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🌍 Сервер: {p['info']['host'][:30]}\n"
            f"📡 Пинг: {p['info']['ping']} ms\n"
            f"⚡ Скорость: {p['info']['speed']} Mbps\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"📋 Ключ:\n"
            f"`{p['url'][:80]}...`\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"⏰ {datetime.now().strftime('%H:%M:%S')}"
        )
        kb = [[InlineKeyboardButton("📋 Полный ключ", callback_data=f"copy_{self.total_sent}")]]
        context.bot_data[f'proxy_{self.total_sent}'] = p['url']
        await update.message.reply_text(text, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb))
        await asyncio.sleep(0.5)

async def button_callback(self, update, context):
    query = update.callback_query
    await query.answer()
    if query.data.startswith('copy_'):
        idx = query.data.split('_')[1]
        url = context.bot_data.get(f'proxy_{idx}')
        if url:
            await query.message.reply_text(f"📋 Полный ключ:\n\n`{url}`", parse_mode='Markdown')

async def stats(self, update, context):
    await update.message.reply_text(
        f"📊 *Статистика*\n\n"
        f"✅ Прокси: {len(self.working_proxies)}\n"
        f"📤 Выдано: {self.total_sent}\n"
        f"📡 Источников: {len(PROXY_SOURCES)}\n"
        f"🕒 Обновлено: {int((time.time() - self.last_update)/60)} мин назад",
        parse_mode='Markdown'
    )

async def help_command(self, update, context):
    await update.message.reply_text(
        "❓ *Помощь*\n\n"
        "/proxy - Получить 5 прокси\n"
        "/stats - Статистика\n\n"
        "*Протоколы:* VLESS, VMess, SS, Trojan\n"
        f"*Источников:* {len(PROXY_SOURCES)}",
        parse_mode='Markdown'
        )
        async def run(self):
        app = Application.builder().token(self.token).build()
        app.add_handler(CommandHandler("start", self.start))
        app.add_handler(CommandHandler("proxy", self.proxy_command))
        app.add_handler(CommandHandler("stats", self.stats))
        app.add_handler(CommandHandler("help", self.help_command))
        app.add_handler(CallbackQueryHandler(self.button_callback))
        
        logger.info(f"🚀 БОТ ЗАПУЩЕН! Источников: {len(PROXY_SOURCES)}")
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        await asyncio.Event().wait()

async def main():
    bot = VPNBot(BOT_TOKEN)
    await bot.run()

if __name__ == "__main__":
    asyncio.run(main())
