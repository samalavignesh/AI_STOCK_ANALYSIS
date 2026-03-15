#!/usr/bin/env python3
"""
📱 GET TELEGRAM CHAT ID - Easy way to find your chat ID
"""

import requests
import json

def get_chat_id():
    """Get your Telegram chat ID"""
    print("📱 HOW TO GET YOUR CHAT ID:")
    print("=" * 40)
    print("1️⃣ Send ANY message to your bot in Telegram")
    print("2️⃣ Copy your bot token from @BotFather")
    print("3️⃣ Enter your bot token below")
    print("4️⃣ This script will show your chat ID")
    print("=" * 40)
    
    # Get bot token from user
    bot_token = input("🔑 Enter your bot token: ").strip()
    
    if not bot_token:
        print("❌ Please enter your bot token")
        return
    
    try:
        # Get updates from Telegram
        url = f"https://api.telegram.org/bot{bot_token}/getUpdates"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            
            if 'result' in data and data['result']:
                # Get the latest message
                latest_update = data['result'][-1]
                chat_id = latest_update['message']['chat']['id']
                
                print(f"\n✅ SUCCESS! Your Chat ID: {chat_id}")
                print(f"📱 Your phone number: {latest_update['message']['chat'].get('first_name', 'Unknown')}")
                print(f"📅 Message received: {latest_update['message']['text']}")
                
                # Show what to copy
                print(f"\n📋 COPY THIS:")
                print(f"chat_id = \"{chat_id}\"")
                print(f"bot_token = \"{bot_token}\"")
                
                return chat_id, bot_token
            else:
                print("❌ No messages found. Please send a message to your bot first!")
                print("📱 Open Telegram, find your bot, and send: /start")
                
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"📝 Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error getting chat ID: {e}")
        print("🔧 Make sure your bot token is correct")
    
    return None, None

def show_configuration_example(chat_id, bot_token):
    """Show how to configure the alert system"""
    print(f"\n🔧 CONFIGURATION EXAMPLE:")
    print("=" * 40)
    print("📝 In telegram_profit_alerts.py, find these lines:")
    print()
    print("self.bot_token = \"YOUR_BOT_TOKEN_HERE\"")
    print("self.chat_id = \"YOUR_CHAT_ID_HERE\"")
    print()
    print("🔄 Replace with:")
    print(f"self.bot_token = \"{bot_token}\"")
    print(f"self.chat_id = \"{chat_id}\"")
    print()
    print("✅ Save the file and run:")
    print("python telegram_profit_alerts.py")

if __name__ == "__main__":
    chat_id, bot_token = get_chat_id()
    if chat_id and bot_token:
        show_configuration_example(chat_id, bot_token)
