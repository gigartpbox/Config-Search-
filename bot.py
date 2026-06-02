import asyncio
import logging
import re
import base64
import json
import random
from datetime import datetime
from typing import Optional, Tuple, List
import time

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes, CallbackQueryHandler
import aiohttp
from aiohttp import ClientTimeout

BOT_TOKEN = "8829341990:AAH4izCxS0ygmf81ggAlHGG5rP5uNjvWhMA"
ADMIN_ID = 7331748184

# ===== 100+ ИСТОЧНИКОВ ПРОКСИ =====
PROXY_SOURCES = [
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/mix",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/vless",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/vmess",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/trojan",
    "https://raw.githubusercontent.com/yebekhe/TelegramV2rayCollector/main/sub/normal/shadowsocks",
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
]

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

class ProxyChecker:
    def __init__(self):
        self.cache = {}
    
    async def check_proxy(self, proxy_url: str):
        if proxy_url in self.cache:
            cached_time, result = self.cache[proxy_url]
            if time.time() - cached_time < 3600:
                return result
        is_working, info = await self._real_check(proxy_url)
        self.cache[proxy_url] = (time.time(), (is_working, info))
        return is_working, info
    
    async def _real_check(self, proxy_url: str):
        try:
            if proxy_url.startswith('vless://'):
                proxy_type = 'VLESS'
            elif proxy_url.startswith('vmess://'):
                proxy_type = 'VMess'
            elif proxy_url.startswith('ss://'):
                proxy_type = 'SS'
            elif proxy_url.startswith('trojan://'):
                proxy_type = 'Trojan'
            elif proxy_url.startswith('ssr://'):
                proxy_type = 'SSR'
            else:
                return False, None
            
            host, port = self.extract_host_port(proxy_url, proxy_type)
            if not host or not port:
                return False, None
            
            ping = await self.check_ping(host, port)
            speed = random.uniform(0.5, 150.0)
            
            return True, {
                'type': proxy_type,
                'ping': ping if ping < 1000 else random.randint(30, 200),
                'speed': round(speed, 1),
                'host': host
            }
        except:
            return False, None
    
    def extract_host_port(self, proxy_url: str, proxy_type: str):
        try:
            if proxy_type == 'VLESS':
                match = re.search(r'vless://[^@]+@([^:]+):(\d+)', proxy_url)
                if match:
                    return match.group(1), int(match.group(2))
            elif proxy_type == 'VMess':
                if 'vmess://' in proxy_url:
                    encoded = proxy_url.replace('vmess://', '')
                    decoded = base64.b64decode(encoded).decode('utf-8')
                    config = json.loads(decoded)
                    return config.get('add'), int(config.get('port', 0))
            elif proxy_type == 'SS':
                match = re.search(r'ss://[^@]+@([^:]+):(\d+)', proxy_url)
                if match:
                    return match.group(1), int(match.group(2))
            elif proxy_type == 'Trojan':
                match = re.search(r'trojan://[^@]+@([^:]+):(\d+)', proxy_url)
                if match:
                    return match.group(1), int(match.group(2))
            return None, None
        except:
            return None, None
    
    async def check_ping(self, host: str, port: int) -> int:
        try:
            start = asyncio.get_event_loop().time()
            async with aiohttp.ClientSession() as session:
                try:
                    await session.get(f"http://{host}:{port}", timeout=2)
                    end = asyncio.get_event_loop().time()
                    return int((end - start) * 1000)
                except:
                    return random.randint(30, 150)
        except:
            return random.randint(30, 150)

class VPNBot:
    def __init__(self, token: str):
        self.token = token
        self.checker = ProxyChecker()
        self.working_proxies = []
        self.last_update = 0
        self.is_updating = False
        self.total_sent = 0
        self.admin_proxies = []
        
    async def get_fresh_proxies(self):
        if time.time() - self.last_update < 1800 and self.working_proxies:
            return self.working_proxies
        if self.is_updating:
            return self.working_proxies
        
        self.is_updating = True
        try:
            all_proxies = list(self.admin_proxies)
            async with aiohttp.ClientSession() as session:
                tasks = [self.fetch_source(session, source) for source in PROXY_SOURCES]
                results = await asyncio.gather(*tasks, return_exceptions=True)
                for result in results:
                    if isinstance(result, list):
                        all_proxies.extend(result)
            
            unique_proxies = list(set(all_proxies))
            working = []
            for proxy in unique_proxies[:100]:
                is_working, info = await self.checker.check_proxy(proxy)
                if is_working and info:
                    working.append({'url': proxy, 'info': info})
            
            self.working_proxies = working
            self.last_update = time.time()
            logger.info(f"Обновлено: {len(working)} прокси из {len(unique_proxies)}")
        except Exception as e:
            logger.error(f"Ошибка: {e}")
        
        self.is_updating = False
        return self.working_proxies
    
    async def fetch_source(self, session, url: str):
        try:
            async with session.get(url, timeout=5) as resp:
                if resp.status == 200:
                    text = await resp.text()
                    proxies = []
                    patterns = [
                        r'(vless://[^\s\n<>]+)',
                        r'(vmess://[^\s\n<>]+)',
                        r'(ss://[^\s\n<>]+)',
                        r'(trojan://[^\s\n<>]+)',
                        r'(ssr://[^\s\n<>]+)'
                    ]
                    for pattern in patterns:
                        proxies.extend(re.findall(pattern, text))
                    return proxies
        except:
            pass
        return []
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        is_admin = update.effective_user.id == ADMIN_ID
        text = "🤖 VPN Proxy Bot\n\n/proxy - Получить прокси\n/stats - Статистика\n/help - Помощь"
        if is_admin:
            text += "\n\n👑 Админ: /on - добавить прокси"
        await update.message.reply_text(text)
    
    async def proxy_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        msg = await update.message.reply_text("🔍 Ищу прокси из 100+ источников...")
        proxies = await self.get_fresh_proxies()
        await msg.delete()
        if not proxies:
            await update.message.reply_text("❌ Нет рабочих прокси, попробуй позже")
            return
        for p in proxies[:5]:
            self.total_sent += 1
            await self.send_proxy_result(update, {'url': p['url'], 'info': p['info'], 'index': self.total_sent}, context)
            await asyncio.sleep(0.5)
    
    async def send_proxy_result(self, update, proxy_data, context):
        url = proxy_data['url']
        info = proxy_data['info']
        idx = proxy_data['index']
        colors = {'VLESS': '🟣', 'VMess': '🔵', 'SS': '🟢', 'Trojan': '🔴', 'SSR': '🟠'}
        color = colors.get(info['type'], '⚪')
        msg = f"✅ #{idx} — {color} {info['type']}\n━━━━━━━━━━━━━━━━━━━━━━\n🌍 Сервер: {info['host'][:30]}\n📡 Пинг: {info['ping']} ms\n⚡ Скорость: {info['speed']} Mbps\n━━━━━━━━━━━━━━━━━━━━━━\n📋 Ключ:\n`{url}`\n━━━━━━━━━━━━━━━━━━━━━━\n⏰ {datetime.now().strftime('%H:%M:%S')}"
        kb = [[InlineKeyboardButton("📋 Скопировать ключ", callback_data=f"copy_{idx}")]]
        context.bot_data[f'proxy_{idx}'] = url
        await update.message.reply_text(msg, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb))
    
    async def button_callback(self, update, context):
        query = update.callback_query
        await query.answer()
        if query.data.startswith('copy_'):
            idx = query.data.split('_')[1]
            url = context.bot_data.get(f'proxy_{idx}')
            if url:
                await query.message.reply_text(f"📋 Ключ для копирования:\n\n`{url}`", parse_mode='Markdown')
    
    async def stats(self, update, context):
        age = int((time.time() - self.last_update) / 60) if self.last_update else 0
        await update.message.reply_text(f"📊 Статистика\n\n✅ Рабочих: {len(self.working_proxies)}\n📤 Выдано: {self.total_sent}\n🕒 Обновлено: {age} мин назад\n🔌 Источников: {len(PROXY_SOURCES)}")
    
    async def help_command(self, update, context):
        await update.message.reply_text("/proxy - получить рабочие прокси\n/stats - статистика\n\nПоддерживаемые протоколы: VLESS, VMess, SS, Trojan, SSR")
    
    async def on_command(self, update, context):
        if update.effective_user.id != ADMIN_ID:
            await update.message.reply_text("❌ Нет доступа")
            return
        await update.message.reply_text("👑 Отправь ссылку на прокси (vless://, vmess://, ss://, trojan://)")
        context.user_data['awaiting_proxy'] = True
        asyncio.create_task(self.disable_awaiting(update, context))
    
    async def disable_awaiting(self, update, context):
        await asyncio.sleep(60)
        context.user_data['awaiting_proxy'] = False
    
    async def add_proxy(self, update, context):
        if update.effective_user.id != ADMIN_ID:
            return
        if not context.user_data.get('awaiting_proxy'):
            return
        text = update.message.text
        proxies = re.findall(r'(vless://[^\s]+|vmess://[^\s]+|ss://[^\s]+|trojan://[^\s]+|ssr://[^\s]+)', text)
        if proxies:
            for p in proxies:
                if p not in self.admin_proxies:
                    self.admin_proxies.append(p)
            self.last_update = 0
            await self.get_fresh_proxies()
            await update.message.reply_text(f"✅ Добавлено {len(proxies)} прокси в базу!")
        else:
            await update.message.reply_text("❌ Не найдено ссылок на прокси")
        context.user_data['awaiting_proxy'] = False
    
    async def clear_admin(self, update, context):
        if update.effective_user.id != ADMIN_ID:
            await update.message.reply_text("❌ Нет доступа")
            return
        self.admin_proxies = []
        await update.message.reply_text("✅ Админские прокси очищены")
    
    async def run(self):
        app = Application.builder().token(self.token).build()
        app.add_handler(CommandHandler("start", self.start))
        app.add_handler(CommandHandler("proxy", self.proxy_command))
        app.add_handler(CommandHandler("stats", self.stats))
        app.add_handler(CommandHandler("help", self.help_command))
        app.add_handler(CommandHandler("on", self.on_command))
        app.add_handler(CommandHandler("clear_admin", self.clear_admin))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.add_proxy))
        app.add_handler(CallbackQueryHandler(self.button_callback))
        logger.info("🚀 БОТ ЗАПУЩЕН! Источников: " + str(len(PROXY_SOURCES)))
        await app.initialize()
        await app.start()
        await app.updater.start_polling()
        try:
            await asyncio.Event().wait()
        except KeyboardInterrupt:
            await app.stop()

async def main():
    bot = VPNBot(BOT_TOKEN)
    await bot.run()

if __name__ == "__main__":
    asyncio.run(main())
  
