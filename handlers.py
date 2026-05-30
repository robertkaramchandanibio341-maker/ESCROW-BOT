import re
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from datetime import datetime
import asyncio

from config import OWNER_ID, ESCROW_UPI, DEAL_FEE
from database import *
from utils import *

router = Router()

# ========== COMMANDS ==========

@router.message(Command("start"))
async def cmd_start(message: Message):
    welcome = """🤝 *𝑽𝑬𝑵𝑶𝑴 𝑿 𝑬𝑺𝑪𝑹𝑶𝑾 𝑺𝑬𝑹𝑽𝑰𝑪𝑬*

➤ 𝑺𝑬𝑵𝑫 𝑨 𝑽𝑨𝑳𝑰𝑫 𝑫𝑬𝑨𝑳 𝑭𝑶𝑹𝑴

➤ 𝑩𝑶𝑻𝑯 𝑷𝑨𝑹𝑻𝑰𝑬𝑺 𝑴𝑼𝑺𝑻 𝑪𝑶𝑵𝑭𝑰𝑹𝑴

➤ 𝑼𝑺𝑬 /cancel 𝑫𝑬𝑨𝑳_𝑰𝑫 𝑻𝑶 𝑪𝑨𝑵𝑪𝑬𝑳

➤ 𝑼𝑺𝑬 /release 𝑫𝑬𝑨𝑳_𝑰𝑫 𝑨𝑭𝑻𝑬𝑹 𝑫𝑬𝑨𝑳 𝑰𝑺 𝑪𝑶𝑴𝑷𝑳𝑬𝑻𝑬𝑫

━━━━━━━━━━━━━━━━━━"""
    await message.reply(welcome, parse_mode="Markdown")

@router.message(Command("cancel"))
async def cmd_cancel(message: Message):
    args = message.text.split()
    if len(args) != 2:
        await message.reply("❌ 𝑼𝒔𝒂𝒈𝒆: /cancel 𝑫𝑬𝑨𝑳_𝑰𝑫")
        return
    
    deal_id = args[1].upper()
    deal = get_deal(deal_id)
    
    if not deal:
        await message.reply(f"❌ 𝑫𝑬𝑨𝑳 #{deal_id} 𝑵𝑶𝑻 𝑭𝑶𝑼𝑵𝑫")
        return
    
    username = message.from_user.username.lower() if message.from_user.username else ""
    if username not in [deal['buyer'], deal['seller']] and message.from_user.id != OWNER_ID:
        await message.reply("❌ 𝒀𝑶𝑼 𝑨𝑹𝑬 𝑵𝑶𝑻 𝑨𝑼𝑻𝑯𝑶𝑹𝑰𝒁𝑬𝑫 𝑻𝑶 𝑪𝑨𝑵𝑪𝑬𝑳 𝑻𝑯𝑰𝑺 𝑫𝑬𝑨𝑳")
        return
    
    if deal['status'] in ['completed', 'cancelled']:
        await message.reply(f"❌ 𝑫𝑬𝑨𝑳 #{deal_id} 𝑰𝑺 𝑨𝑳𝑹𝑬𝑨𝑫𝒀 {deal['status'].upper()}")
        return
    
    cancel_deal(deal_id)
    
    cancel_msg = f"""❌ 𝑫𝑬𝑨𝑳 𝑪𝑨𝑵𝑪𝑬𝑳𝑳𝑬𝑫

➤ 𝑫𝑬𝑨𝑳 𝑰𝑫 ➜ #{deal_id}
➤ 𝑺𝑻𝑨𝑻𝑼𝑺 ➜ 𝑪𝑨𝑵𝑪𝑬𝑳𝑳𝑬𝑫

━━━━━━━━━━━━━━━━━━"""
    await message.reply(cancel_msg, parse_mode="Markdown")
    
    await message.bot.send_message(OWNER_ID, f"❌ 𝑫𝑬𝑨𝑳 𝑪𝑨𝑵𝑪𝑬𝑳𝑳𝑬𝑫\n➤ #{deal_id}\n➤ 𝑩𝒀: @{username}")

@router.message(Command("release"))
async def cmd_release(message: Message):
    args = message.text.split()
    if len(args) != 2:
        await message.reply("❌ 𝑼𝒔𝒂𝒈𝒆: /release 𝑫𝑬𝑨𝑳_𝑰𝑫")
        return
    
    deal_id = args[1].upper()
    deal = get_deal(deal_id)
    
    if not deal:
        await message.reply(f"❌ 𝑫𝑬𝑨𝑳 #{deal_id} 𝑵𝑶𝑻 𝑭𝑶𝑼𝑵𝑫")
        return
    
    username = message.from_user.username.lower() if message.from_user.username else ""
    if username != deal['buyer']:
        await message.reply("❌ 𝑶𝑵𝑳𝒀 𝑻𝑯𝑬 𝑩𝑼𝒀𝑬𝑹 𝑪𝑨𝑵 𝑹𝑬𝑸𝑼𝑬𝑺𝑻 𝑹𝑬𝑳𝑬𝑨𝑺𝑬")
        return
    
    if deal['status'] != 'payment_received':
        await message.reply(f"❌ 𝑫𝑬𝑨𝑳 #{deal_id} 𝑰𝑺 𝑵𝑶𝑻 𝑹𝑬𝑨𝑫𝒀 𝑭𝑶𝑹 𝑹𝑬𝑳𝑬𝑨𝑺𝑬")
        return
    
    set_release_requested(deal_id)
    
    release_msg = f"""✅ 𝑹𝑬𝑳𝑬𝑨𝑺𝑬 𝑹𝑬𝑸𝑼𝑬𝑺𝑻 𝑺𝑼𝑩𝑴𝑰𝑻𝑻𝑬𝑫

➤ 𝑫𝑬𝑨𝑳 𝑰𝑫 ➜ #{deal_id}
➤ 𝑷𝑳𝑬𝑨𝑺𝑬 𝑾𝑨𝑰𝑻 𝟏𝟎-𝟑𝟎 𝑴𝑰𝑵𝑼𝑻𝑬𝑺

━━━━━━━━━━━━━━━━━━"""
    await message.reply(release_msg, parse_mode="Markdown")
    
    # Ask seller for UPI ID
    seller_msg = f"""✅ 𝑹𝑬𝑳𝑬𝑨𝑺𝑬 𝑹𝑬𝑸𝑼𝑬𝑺𝑻 𝑹𝑬𝑪𝑬𝑰𝑽𝑬𝑫

➤ 𝑫𝑬𝑨𝑳 𝑰𝑫 ➜ #{deal_id}
➤ 𝑩𝑼𝒀𝑬𝑹 @{deal['buyer']} 𝑯𝑨𝑺 𝑪𝑶𝑵𝑭𝑰𝑹𝑴𝑬𝑫 𝑻𝑯𝑬 𝑫𝑬𝑨𝑳

━━━━━━━━━━━━━━━━━━
➤ 𝑷𝑳𝑬𝑨𝑺𝑬 𝑺𝑬𝑵𝑫 𝒀𝑶𝑼𝑹 𝑼𝑷𝑰 𝑰𝑫 𝑭𝑶𝑹 𝑷𝑨𝒀𝑴𝑬𝑵𝑻 𝑹𝑬𝑳𝑬𝑨𝑺𝑬
━━━━━━━━━━━━━━━━━━"""
    
    if deal['seller_chat_id']:
        await message.bot.send_message(deal['seller_chat_id'], seller_msg, parse_mode="Markdown")
    else:
        await message.reply(seller_msg, parse_mode="Markdown")
    
    await message.bot.send_message(OWNER_ID, f"✅ 𝑹𝑬𝑳𝑬𝑨𝑺𝑬 𝑹𝑬𝑸𝑼𝑬𝑺𝑻\n➤ #{deal_id}\n➤ 𝑩𝒀: @{username}")

@router.message(Command("help"))
async def cmd_help(message: Message):
    help_text = """🤖 𝑽𝑬𝑵𝑶𝑴 𝑿 𝑬𝑺𝑪𝑹𝑶𝑾 𝑯𝑬𝑳𝑷

➤ /start - 𝑺𝒕𝒂𝒓𝒕 𝒕𝒉𝒆 𝒃𝒐𝒕

➤ /cancel 𝑫𝑬𝑨𝑳_𝑰𝑫 - 𝑪𝒂𝒏𝒄𝒆𝒍 𝒂 𝒅𝒆𝒂𝒍

➤ /release 𝑫𝑬𝑨𝑳_𝑰𝑫 - 𝑹𝒆𝒒𝒖𝒆𝒔𝒕 𝒓𝒆𝒍𝒆𝒂𝒔𝒆

➤ /help - 𝑺𝒉𝒐𝒘 𝒕𝒉𝒊𝒔 𝒉𝒆𝒍𝒑

━━━━━━━━━━━━━━━━━━

𝑻𝑶 𝑪𝑹𝑬𝑨𝑻𝑬 𝑨 𝑫𝑬𝑨𝑳, 𝑺𝑬𝑵𝑫:

𝑬𝑺𝑪𝑹𝑶𝑾 𝑫𝑬𝑨𝑳 𝑭𝑶𝑹𝑴 !!!

𝑫𝑬𝑨𝑳 𝑨𝑴𝑶𝑼𝑵𝑻 :-
𝑩𝑼𝒀𝑬𝑹𝑺 :-
𝑺𝑬𝑳𝑳𝑬𝑹 :-
𝑫𝑬𝑨𝑳 𝑫𝑬𝑻𝑨𝑰𝑳 :-
𝑪𝑶𝑵𝑫𝑰𝑻𝑰𝑶𝑵 :-
𝑬𝑺𝑪𝑹𝑶𝑾 𝑻𝑰𝑳𝑳 :-
━━━━━━━━━━━━━━━━━━"""
    await message.reply(help_text, parse_mode="Markdown")

@router.message(Command("admins"))
async def cmd_admins(message: Message):
    if message.from_user.id != OWNER_ID:
        await message.reply("❌ 𝑶𝑵𝑳𝒀 𝑶𝑾𝑵𝑬𝑹 𝑪𝑨𝑵 𝑼𝑺𝑬 𝑻𝑯𝑰𝑺 𝑪𝑶𝑴𝑴𝑨𝑵𝑫")
        return
    
    deals = get_all_active_deals()
    if not deals:
        await message.reply("📭 𝑵𝑶 𝑨𝑪𝑻𝑰𝑽𝑬 𝑫𝑬𝑨𝑳𝑺")
        return
    
    msg = "📋 𝑨𝑪𝑻𝑰𝑽𝑬 𝑫𝑬𝑨𝑳𝑺\n\n"
    for deal in deals:
        msg += f"➤ #{deal['deal_id']} | ₹{deal['amount']} | {deal['status']}\n"
        msg += f"   👤 @{deal['buyer']} ⇄ @{deal['seller']}\n\n"
    
    await message.reply(msg, parse_mode="Markdown")

@router.message(Command("releasedone"))
async def cmd_release_done(message: Message):
    if message.from_user.id != OWNER_ID:
        await message.reply("❌ 𝑶𝑵𝑳𝒀 𝑶𝑾𝑵𝑬𝑹 𝑪𝑨𝑵 𝑼𝑺𝑬 𝑻𝑯𝑰𝑺 𝑪𝑶𝑴𝑴𝑨𝑵𝑫")
        return
    
    args = message.text.split()
    if len(args) != 2:
        await message.reply("❌ 𝑼𝒔𝒂𝒈𝒆: /releasedone 𝑫𝑬𝑨𝑳_𝑰𝑫")
        return
    
    deal_id = args[1].upper()
    deal = get_deal(deal_id)
    
    if not deal:
        await message.reply(f"❌ 𝑫𝑬𝑨𝑳 #{deal_id} 𝑵𝑶𝑻 𝑭𝑶𝑼𝑵𝑫")
        return
    
    complete_deal(deal_id)
    
    complete_msg = f"""✅ 𝑹𝑬𝑳𝑬𝑨𝑺𝑬 𝑪𝑶𝑴𝑷𝑳𝑬𝑻𝑬𝑫

➤ 𝑫𝑬𝑨𝑳 𝑰𝑫 ➜ #{deal_id}
➤ 𝑨𝑴𝑶𝑼𝑵𝑻 ➜ ₹{deal['amount']}

🤝 𝑻𝑯𝑨𝑵𝑲𝑺 𝑭𝑶𝑹 𝑼𝑺𝑰𝑵𝑮 𝑽𝑬𝑵𝑶𝑴 𝑿 𝑬𝑺𝑪𝑹𝑶𝑾 𝑺𝑬𝑹𝑽𝑰𝑪𝑬

━━━━━━━━━━━━━━━━━━"""
    
    if deal['buyer_chat_id']:
        await message.bot.send_message(deal['buyer_chat_id'], complete_msg, parse_mode="Markdown")
    if deal['seller_chat_id']:
        await message.bot.send_message(deal['seller_chat_id'], complete_msg, parse_mode="Markdown")
    
    await message.reply(f"✅ 𝑹𝑬𝑳𝑬𝑨𝑺𝑬 𝑪𝑶𝑴𝑷𝑳𝑬𝑻𝑬𝑫 𝑭𝑶𝑹 #{deal_id}")

# ========== SELLER UPI HANDLER ==========
@router.message()
async def handle_seller_upi(message: Message):
    text = message.text.strip()
    username = message.from_user.username.lower() if message.from_user.username else ""
    
    # UPI ID pattern check
    upi_pattern = r'^[\w\.\-]+@[\w\.\-]+$'
    
    if re.match(upi_pattern, text):
        conn = get_db()
        deal = conn.execute('''
            SELECT * FROM deals 
            WHERE seller = ? AND status = 'release_requested'
            ORDER BY id DESC LIMIT 1
        ''', (username,)).fetchone()
        conn.close()
        
        if deal:
            save_pending_release(deal['deal_id'], text)
            
            await message.reply(f"✅ 𝑼𝑷𝑰 𝑰𝑫 𝑹𝑬𝑪𝑬𝑰𝑽𝑬𝑫\n\n➤ 𝑫𝑬𝑨𝑳 #{deal['deal_id']}\n➤ 𝑼𝑷𝑰: `{text}`\n\n➤ 𝑾𝑨𝑰𝑻 𝑭𝑶𝑹 𝑨𝑫𝑴𝑰𝑵 𝑻𝑶 𝑹𝑬𝑳𝑬𝑨𝑺𝑬 𝑷𝑨𝒀𝑴𝑬𝑵𝑻", parse_mode="Markdown")
            
            await message.bot.send_message(OWNER_ID, f"💰 𝑼𝑷𝑰 𝑹𝑬𝑪𝑬𝑰𝑽𝑬𝑫\n➤ #{deal['deal_id']}\n➤ @{username}\n➤ `{text}`\n\n➤ /releasedone {deal['deal_id']}", parse_mode="Markdown")

# ========== FORM DETECTION ==========
@router.message()
async def handle_form(message: Message):
    text = message.text
    
    if "ESCROW DEAL FORM" in text.upper():
        form_data = extract_form_data(text)
        is_valid, empty_field = validate_form(form_data)
        
        if not is_valid:
            await message.reply(f"❌ 𝑰𝑵𝑪𝑶𝑴𝑷𝑳𝑬𝑻𝑬 𝑫𝑬𝑨𝑳 𝑭𝑶𝑹𝑴\n\n➤ {empty_field.upper()} 𝑰𝑺 𝑬𝑴𝑷𝑻𝒀\n\n➤ 𝑷𝑳𝑬𝑨𝑺𝑬 𝑭𝑰𝑳𝑳 𝑨𝑳𝑳 𝑹𝑬𝑸𝑼𝑰𝑹𝑬𝑫 𝑭𝑰𝑬𝑳𝑫𝑺", parse_mode="Markdown")
            return
        
        buyer = form_data['buyer']
        seller = form_data['seller']
        amount = int(form_data['amount'])
        deal_details = form_data['deal_details']
        condition = form_data['condition']
        escrow_till = form_data['escrow_till']
        
        # Get chat IDs
        buyer_chat_id = None
        seller_chat_id = None
        
        try:
            buyer_member = await message.bot.get_chat(f"@{buyer}")
            buyer_chat_id = buyer_member.id
        except:
            pass
        
        try:
            seller_member = await message.bot.get_chat(f"@{seller}")
            seller_chat_id = seller_member.id
        except:
            pass
        
        deal_id = create_deal(buyer, seller, amount, deal_details, condition, escrow_till, buyer_chat_id, seller_chat_id)
        save_message_id(deal_id, message.chat.id, message.message_id)
        
        total_amount = amount + DEAL_FEE
        
        new_deal_msg = f"""🤝 𝑵𝑬𝑾 𝑫𝑬𝑨𝑳 𝑪𝑹𝑬𝑨𝑻𝑬𝑫

➤ 𝑫𝑬𝑨𝑳 𝑰𝑫 ➜ #{deal_id}
➤ 𝑨𝑴𝑶𝑼𝑵𝑻 ➜ ₹{amount}
➤ 𝑭𝑬𝑬 ➜ ₹{DEAL_FEE}
➤ 𝑻𝑶𝑻𝑨𝑳 ➜ ₹{total_amount}
➤ 𝑩𝑼𝒀𝑬𝑹 ➜ @{buyer}
➤ 𝑺𝑬𝑳𝑳𝑬𝑹 ➜ @{seller}
➤ 𝑫𝑬𝑨𝑳 𝑫𝑬𝑻𝑨𝑰𝑳 ➜ {deal_details}
➤ 𝑪𝑶𝑵𝑫𝑰𝑻𝑰𝑶𝑵 ➜ {condition}
➤ 𝑬𝑺𝑪𝑹𝑶𝑾 𝑻𝑰𝑳𝑳 ➜ {escrow_till}

━━━━━━━━━━━━━━━━━━
𝑩𝑶𝑻𝑯 𝑷𝑨𝑹𝑻𝑰𝑬𝑺 𝑴𝑼𝑺𝑻 𝑹𝑬𝑷𝑳𝒀 𝑾𝑰𝑻𝑯 "𝑨𝑮𝑹𝑬𝑬"
━━━━━━━━━━━━━━━━━━"""
        
        sent_msg = await message.reply(new_deal_msg, parse_mode="Markdown")
        save_message_id(deal_id, message.chat.id, sent_msg.message_id)
        
        await message.bot.send_message(OWNER_ID, f"🆕 𝑵𝑬𝑾 𝑫𝑬𝑨𝑳\n➤ #{deal_id}\n➤ ₹{amount}\n➤ @{buyer} ⇄ @{seller}")
        
        return

# ========== AGREEMENT HANDLER ==========
@router.message(F.text)
async def handle_agreement(message: Message):
    text = message.text.strip().lower()
    username = message.from_user.username.lower() if message.from_user.username else ""
    
    if text == "agree":
        if not username:
            await message.reply("❌ 𝑷𝑳𝑬𝑨𝑺𝑬 𝑺𝑬𝑻 𝑨 𝑼𝑺𝑬𝑹𝑵𝑨𝑴𝑬 𝑭𝑰𝑹𝑺𝑻")
            return
        
        deal = get_pending_deal_by_user(username)
        
        if not deal:
            await message.reply("❌ 𝒀𝑶𝑼 𝑨𝑹𝑬 𝑵𝑶𝑻 𝑨 𝑷𝑨𝑹𝑻 𝑶𝑭 𝑨𝑵𝒀 𝑷𝑬𝑵𝑫𝑰𝑵𝑮 𝑫𝑬𝑨𝑳")
            return
        
        if username == deal['buyer']:
            if deal['buyer_confirmed'] == 1:
                await message.reply("❌ 𝒀𝑶𝑼 𝑯𝑨𝑽𝑬 𝑨𝑳𝑹𝑬𝑨𝑫𝒀 𝑪𝑶𝑵𝑭𝑰𝑹𝑴𝑬𝑫")
                return
            confirm_buyer(deal['deal_id'])
            await message.reply(f"✅ 𝑪𝑶𝑵𝑭𝑰𝑹𝑴𝑨𝑻𝑰𝑶𝑵 𝑹𝑬𝑪𝑬𝑰𝑽𝑬𝑫 𝑭𝑹𝑶𝑴 @{username}\n\n➤ 𝑾𝑨𝑰𝑻𝑰𝑵𝑮 𝑭𝑶𝑹 𝑻𝑯𝑬 𝑺𝑬𝑳𝑳𝑬𝑹 𝑻𝑶 𝑪𝑶𝑵𝑭𝑰𝑹𝑴", parse_mode="Markdown")
        
        elif username == deal['seller']:
            if deal['seller_confirmed'] == 1:
                await message.reply("❌ 𝒀𝑶𝑼 𝑯𝑨𝑽𝑬 𝑨𝑳𝑹𝑬𝑨𝑫𝒀 𝑪𝑶𝑵𝑭𝑰𝑹𝑴𝑬𝑫")
                return
            confirm_seller(deal['deal_id'])
            await message.reply(f"✅ 𝑪𝑶𝑵𝑭𝑰𝑹𝑴𝑨𝑻𝑰𝑶𝑵 𝑹𝑬𝑪𝑬𝑰𝑽𝑬𝑫 𝑭𝑹𝑶𝑴 @{username}\n\n➤ 𝑾𝑨𝑰𝑻𝑰𝑵𝑮 𝑭𝑶𝑹 𝑻𝑯𝑬 𝑩𝑼𝒀𝑬𝑹 𝑻𝑶 𝑪𝑶𝑵𝑭𝑰𝑹𝑴", parse_mode="Markdown")
        
        if get_both_confirmed(deal['deal_id']):
            update_deal_status(deal['deal_id'], 'agreed')
            total_amount = deal['amount'] + DEAL_FEE
            
            both_msg = f"""✅ 𝑩𝑶𝑻𝑯 𝑷𝑨𝑹𝑻𝑰𝑬𝑺 𝑯𝑨𝑽𝑬 𝑪𝑶𝑵𝑭𝑰𝑹𝑴𝑬𝑫

➤ 𝑫𝑬𝑨𝑳 𝑰𝑫 ➜ #{deal['deal_id']}
➤ 𝑫𝑬𝑨𝑳 𝑪𝑨𝑵 𝑵𝑶𝑾 𝑷𝑹𝑶𝑪𝑬𝑬𝑫

━━━━━━━━━━━━━━━━━━
➤ 𝑷𝑳𝑬𝑨𝑺𝑬 𝑷𝑨𝒀 ₹{total_amount} 𝑻𝑶 𝑻𝑯𝑬 𝑸𝑹 𝑩𝑬𝑳𝑶𝑾
━━━━━━━━━━━━━━━━━━"""
            
            await message.reply(both_msg, parse_mode="Markdown")
            
            qr_bytes = generate_qr(total_amount)
            caption = f"""➤ 𝑨𝑴𝑶𝑼𝑵𝑻 𝑻𝑶 𝑩𝑬 𝑷𝑨𝑰𝑫 ➜ ₹{total_amount}

➤ 𝑺𝑬𝑵𝑫 𝑺𝑪𝑹𝑬𝑬𝑵𝑺𝑯𝑶𝑻 𝑨𝑭𝑻𝑬𝑹 𝑷𝑨𝒀𝑴𝑬𝑵𝑻

➤ 𝑫𝑶𝑵'𝑻 𝑷𝑨𝒀 𝑰𝑵 𝑨𝑵𝒀 𝑫𝑴

➤ 𝑷𝑨𝒀 𝑶𝑵𝑳𝒀 𝑶𝑵 𝑻𝑯𝑰𝑺 𝑸𝑹

➤ 𝑭𝑶𝑹 𝑨𝑵𝒀 𝑺𝑼𝑷𝑷𝑶𝑹𝑻 ➜ @VENOMX_HERE

⚠️ 𝑬𝑺𝑪𝑹𝑶𝑾 𝑭𝑬𝑬𝑺 𝑨𝑹𝑬 𝑵𝑶𝑵-𝑹𝑬𝑭𝑼𝑵𝑫𝑨𝑩𝑳𝑬"""
            
            await message.reply_photo(qr_bytes, caption=caption, parse_mode="Markdown")
            update_deal_status(deal['deal_id'], 'awaiting_payment')
    
    elif any(word in text for word in ["agree", "confirm", "yes", "ok"]):
        conn = get_db()
        pending_deal = conn.execute('SELECT * FROM deals WHERE status = "pending" AND (buyer_confirmed = 0 OR seller_confirmed = 0)').fetchone()
        conn.close()
        
        if pending_deal and username not in [pending_deal['buyer'], pending_deal['seller']]:
            await message.reply("❌ 𝒀𝑶𝑼 𝑨𝑹𝑬 𝑵𝑶𝑻 𝑨 𝑷𝑨𝑹𝑻 𝑶𝑭 𝑻𝑯𝑰𝑺 𝑫𝑬𝑨𝑳\n\n➤ 𝑫𝑶 𝑵𝑶𝑻 𝑰𝑵𝑻𝑬𝑹𝑭𝑬𝑹𝑬\n➤ 𝑺𝑼𝑪𝑯 𝑨𝑪𝑻𝑰𝑶𝑵𝑺 𝑴𝑨𝒀 𝑹𝑬𝑺𝑼𝑳𝑻 𝑰𝑵 𝑨 𝑩𝑨𝑵", parse_mode="Markdown")