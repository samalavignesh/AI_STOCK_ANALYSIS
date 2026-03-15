#!/usr/bin/env python3
"""
🤖 TELEGRAM PROFIT ALERTS - Get Telegram Messages for Profitable Stocks
💰 Free, instant, rich formatting alerts via Telegram bot
"""

import json
import urllib.request
import urllib.parse
import time
import requests
from datetime import datetime
import random

class TelegramProfitAlerts:
    """Telegram bot for profit alerts"""
    
    def __init__(self):
        print("🤖 TELEGRAM PROFIT ALERTS INITIALIZED!")
        print("💰 Get instant Telegram messages for profitable stocks")
        print("📱 Free, instant, rich formatting")
        
        # Import the profit machine
        from ultimate_profit_machine import UltimateProfitMachine
        self.profit_machine = UltimateProfitMachine()
        
        # Telegram settings (you need to configure these)
        self.bot_token = "YOUR_BOT_TOKEN_HERE"  # Get from @BotFather
        self.chat_id = "YOUR_CHAT_ID_HERE"      # Get by sending message to bot
        
        # Alert settings
        self.alert_threshold = 70  # Alert for Gold picks and above
        self.telegram_threshold = 85  # Telegram for Diamond picks only
        self.last_alerts = []
        self.alert_cooldown = 300   # 5 minutes between same stock alerts
        
        print(f"🤖 Bot Token: {self.bot_token[:20]}..." if len(self.bot_token) > 20 else "🤖 Bot Token: Not configured")
        print(f"📱 Chat ID: {self.chat_id[:10]}..." if len(self.chat_id) > 10 else "📱 Chat ID: Not configured")
        print(f"🚨 Telegram alerts for Diamond picks (85+ score)")
        print(f"💬 Console alerts for Gold picks (70+ score)")
    
    def setup_telegram_bot(self):
        """Setup instructions for Telegram bot"""
        print("\n🤖 TELEGRAM BOT SETUP INSTRUCTIONS:")
        print("=" * 50)
        print("1️⃣ Open Telegram app")
        print("2️⃣ Search for: @BotFather")
        print("3️⃣ Send: /newbot")
        print("4️⃣ Enter bot name: Profit Alert Bot")
        print("5️⃣ Enter username: profit_alert_bot_123")
        print("6️⃣ Copy the bot token (long string)")
        print("7️⃣ Send message to your bot")
        print("8️⃣ Get chat ID from: https://api.telegram.org/bot<TOKEN>/getUpdates")
        print("9️⃣ Update bot_token and chat_id in this code")
        print("=" * 50)
    
    def send_telegram_message(self, message):
        """Send message via Telegram bot"""
        try:
            if self.bot_token == "YOUR_BOT_TOKEN_HERE" or self.chat_id == "YOUR_CHAT_ID_HERE":
                print("⚠️  TELEGRAM NOT CONFIGURED")
                print("📋 Follow setup instructions above")
                self.setup_telegram_bot()
                return False
            
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            
            data = {
                'chat_id': self.chat_id,
                'text': message,
                'parse_mode': 'HTML',
                'disable_web_page_preview': False
            }
            
            response = requests.post(url, json=data, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Telegram message sent: Message ID {result['message_id']}")
                return True
            else:
                print(f"❌ Telegram error: {response.status_code} - {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Telegram sending failed: {e}")
            return False
    
    def format_telegram_message(self, stock_data):
        """Format profit alert for Telegram"""
        symbol = stock_data['symbol']
        current_price = stock_data['price']
        target_price = stock_data['expected_profit']
        profit = target_price - current_price
        profit_pct = (profit / current_price) * 100
        score = stock_data['profit_potential']['profit_score']
        risk = stock_data['profit_potential']['risk_level']
        
        # Rich HTML formatting
        message = f"""
<b>💰 DIAMOND PICK ALERT!</b>

📈 <b>{symbol}</b>
💰 <b>₹{current_price:.2f} → ₹{target_price:.2f}</b>
💵 <b>Profit: ₹{profit:.2f} ({profit_pct:+.1f}%)</b>
📊 <b>Score: {score}/100</b>
⚡ <b>Risk: {risk}</b>

🔥 <b>BUY NOW FOR MAXIMUM PROFIT!</b>

📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        """.strip()
        
        return message
    
    def check_alert_cooldown(self, symbol):
        """Check if we should send alert (avoid spam)"""
        current_time = datetime.now()
        
        # Remove old alerts from cooldown
        self.last_alerts = [
            alert for alert in self.last_alerts 
            if (current_time - alert['time']).total_seconds() < self.alert_cooldown
        ]
        
        # Check if this stock was recently alerted
        for alert in self.last_alerts:
            if alert['symbol'] == symbol:
                return False
        
        return True
    
    def add_alert_to_history(self, symbol, alert_type):
        """Add alert to history"""
        self.last_alerts.append({
            'symbol': symbol,
            'type': alert_type,
            'time': datetime.now()
        })
    
    def send_test_message(self):
        """Send test message to verify Telegram setup"""
        test_message = """
🧪 <b>TELEGRAM TEST MESSAGE</b>

🤖 Your Profit Alert Bot is working!
💰 This is a test message
📱 You'll receive real alerts like this

🎯 <b>Next Steps:</b>
1. Keep this bot running
2. Wait for Diamond picks (85+ score)
3. Buy immediately when alerted
4. Track your profits!

💸 <b>Get ready to make money! 💸</b>
        """.strip()
        
        success = self.send_telegram_message(test_message)
        if success:
            print("✅ Test message sent successfully!")
        else:
            print("❌ Test message failed - check configuration")
        
        return success
    
    def scan_and_alert(self):
        """Scan for profits and send Telegram alerts"""
        print("🔍 SCANNING FOR PROFITABLE OPPORTUNITIES...")
        
        # Get opportunities from profit machine
        opportunities = self.profit_machine.scan_ultimate_profits()
        
        if not opportunities:
            print("📉 No profitable opportunities found")
            return
        
        # Process alerts
        alerts_sent = 0
        
        for opp in opportunities:
            symbol = opp['symbol']
            score = opp['profit_potential']['profit_score']
            
            # Check cooldown
            if not self.check_alert_cooldown(symbol):
                continue
            
            # DIAMOND PICKS - Send Telegram
            if score >= self.telegram_threshold:
                print(f"🔥 DIAMOND PICK FOUND! {symbol} - Score: {score}/100")
                
                # Format and send Telegram message
                message = self.format_telegram_message(opp)
                success = self.send_telegram_message(message)
                
                if success:
                    # Track alert
                    self.add_alert_to_history(symbol, 'TELEGRAM')
                    alerts_sent += 1
                    
                    # Also show console alert
                    profit_pct = ((opp['expected_profit'] - opp['price']) / opp['price']) * 100
                    print(f"📱 Telegram sent: {symbol} - {profit_pct:+.1f}% profit potential")
                
            # GOLD PICKS - Console only
            elif score >= self.alert_threshold:
                print(f"🥇 GOLD PICK FOUND! {symbol} - Score: {score}/100")
                profit_pct = ((opp['expected_profit'] - opp['price']) / opp['price']) * 100
                print(f"💬 Console alert: {symbol} - {profit_pct:+.1f}% profit potential")
                
                # Track alert
                self.add_alert_to_history(symbol, 'CONSOLE')
                alerts_sent += 1
        
        if alerts_sent > 0:
            print(f"📱 Sent {alerts_sent} profit alerts")
        else:
            print("📉 No new alerts (cooldown period)")
    
    def run_telegram_alerts(self):
        """Main Telegram alert system loop"""
        print("🚀 STARTING TELEGRAM PROFIT ALERTS...")
        print("📱 Telegram alerts for Diamond picks (85+ score)")
        print("💬 Console alerts for Gold picks (70+ score)")
        print("⏱️ Scanning every 30 seconds")
        print("🛑 Press Ctrl+C to stop")
        print("=" * 60)
        
        # Test Telegram connection first
        print("🧪 Testing Telegram connection...")
        if not self.send_test_message():
            print("❌ Telegram test failed - please configure your bot")
            print("📋 Follow the setup instructions above")
            return
        
        # Main loop
        while True:
            try:
                print(f"\n📱 TELEGRAM SCAN - {datetime.now().strftime('%H:%M:%S')}")
                print("=" * 60)
                
                # Scan and send alerts
                self.scan_and_alert()
                
                # Wait for next scan
                print(f"\n⏱️ Next Telegram scan in 30 seconds...")
                time.sleep(30)
                
            except KeyboardInterrupt:
                print("\n🛑 Telegram alerts stopped by user")
                break
            except Exception as e:
                print(f"❌ Error in Telegram system: {e}")
                time.sleep(10)
    
    def start_telegram_alerts(self):
        """Start the Telegram alert system"""
        try:
            self.run_telegram_alerts()
        except KeyboardInterrupt:
            print("\n👋 Shutting down Telegram Profit Alerts...")
        finally:
            print("✅ Telegram alert system stopped")

def main():
    """Main function"""
    print("🤖 TELEGRAM PROFIT ALERTS")
    print("=" * 60)
    print("💰 Get instant Telegram messages for profitable stocks")
    print("📱 Free, instant, rich formatting")
    print("🚨 Real-time Diamond and Gold pick alerts")
    print("⚡ 30-second scanning intervals")
    print("=" * 60)
    
    alerts = TelegramProfitAlerts()
    alerts.start_telegram_alerts()

if __name__ == "__main__":
    main()
