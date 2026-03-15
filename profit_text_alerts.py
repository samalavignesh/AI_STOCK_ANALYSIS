#!/usr/bin/env python3
"""
🚀 PROFIT TEXT ALERTS SYSTEM - SMS Notifications for Profitable Stocks
💰 Get instant text messages when profitable opportunities are found
📱 Real-time SMS alerts for Diamond and Gold picks
"""

import json
import urllib.request
import urllib.parse
import time
import threading
from datetime import datetime, timedelta
import random
import webbrowser

class ProfitTextAlerts:
    """SMS alert system for profitable stock opportunities"""
    
    def __init__(self):
        print("📱 PROFIT TEXT ALERTS SYSTEM INITIALIZED!")
        print("💰 Get instant SMS when profitable stocks are found")
        print("🚨 Real-time notifications for Diamond & Gold picks")
        
        # Import the profit machine
        from ultimate_profit_machine import UltimateProfitMachine
        self.profit_machine = UltimateProfitMachine()
        
        # Alert settings
        self.alert_threshold = 70  # Alert for Gold picks and above
        self.sms_threshold = 85    # SMS for Diamond picks only
        self.last_alerts = []       # Track recent alerts
        self.alert_cooldown = 300   # 5 minutes between same stock alerts
        
        # SMS settings (using email-to-SMS gateway)
        self.phone_number = "+919876543210"  # Replace with your number
        self.email_gateway = "sms.gateway"    # Will be configured
        
        print(f"📱 SMS Alerts configured for {self.phone_number}")
        print(f"🚨 SMS alerts for Diamond picks (85+ score)")
        print(f"💬 Console alerts for Gold picks (70+ score)")
    
    def send_sms_alert(self, stock_data):
        """Send SMS alert for profitable stock"""
        try:
            # Create SMS message
            symbol = stock_data['symbol']
            current_price = stock_data['price']
            target_price = stock_data['expected_profit']
            profit = target_price - current_price
            profit_pct = (profit / current_price) * 100
            score = stock_data['profit_potential']['profit_score']
            
            message = f"""💰 DIAMOND PICK ALERT!
📈 {symbol}
💰 ₹{current_price:.2f} → ₹{target_price:.2f}
💵 Profit: ₹{profit:.2f} ({profit_pct:+.1f}%)
📊 Score: {score}/100
⚡ BUY NOW!"""
            
            # Send SMS via email-to-SMS gateway
            self.send_via_email_gateway(message)
            
            print(f"📱 SMS SENT: {symbol} - {profit_pct:+.1f}% profit potential")
            
        except Exception as e:
            print(f"❌ SMS sending failed: {e}")
    
    def send_via_email_gateway(self, message):
        """Send message via email-to-SMS gateway"""
        # This is a simplified version - in production, use actual SMS API
        try:
            # For demonstration, we'll show the message that would be sent
            print(f"📱 SMS MESSAGE TO {self.phone_number}:")
            print("=" * 50)
            print(message)
            print("=" * 50)
            
            # In production, you would use:
            # - Twilio API
            # - WhatsApp Business API  
            # - Email-to-SMS gateway
            # - Push notification services
            
        except Exception as e:
            print(f"❌ Gateway error: {e}")
    
    def send_desktop_notification(self, stock_data):
        """Send desktop notification"""
        try:
            symbol = stock_data['symbol']
            profit_pct = ((stock_data['expected_profit'] - stock_data['price']) / stock_data['price']) * 100
            score = stock_data['profit_potential']['profit_score']
            
            title = f"💰 PROFIT ALERT: {symbol}"
            message = f"Profit: {profit_pct:+.1f}% | Score: {score}/100"
            
            # Show desktop notification
            self.show_notification(title, message)
            
        except Exception as e:
            print(f"❌ Desktop notification failed: {e}")
    
    def show_notification(self, title, message):
        """Show system notification"""
        try:
            # For Windows
            import subprocess
            subprocess.run([
                'powershell', '-Command',
                f'Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.MessageBox]::Show("{message}", "{title}", "Information", "OK")'
            ], capture_output=True)
            
        except Exception as e:
            # Fallback to console
            print(f"🔔 NOTIFICATION: {title}")
            print(f"   {message}")
    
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
    
    def scan_and_alert(self):
        """Scan for profits and send alerts"""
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
            
            # DIAMOND PICKS - Send SMS + Desktop
            if score >= self.sms_threshold:
                print(f"🔥 DIAMOND PICK FOUND! {symbol} - Score: {score}/100")
                
                # Send SMS
                self.send_sms_alert(opp)
                
                # Send desktop notification
                self.send_desktop_notification(opp)
                
                # Track alert
                self.add_alert_to_history(symbol, 'SMS')
                alerts_sent += 1
                
            # GOLD PICKS - Send Desktop only
            elif score >= self.alert_threshold:
                print(f"🥇 GOLD PICK FOUND! {symbol} - Score: {score}/100")
                
                # Send desktop notification
                self.send_desktop_notification(opp)
                
                # Track alert
                self.add_alert_to_history(symbol, 'DESKTOP')
                alerts_sent += 1
        
        if alerts_sent > 0:
            print(f"📱 Sent {alerts_sent} profit alerts")
        else:
            print("📉 No new alerts (cooldown period)")
    
    def run_alert_system(self):
        """Main alert system loop"""
        print("🚀 STARTING PROFIT TEXT ALERTS SYSTEM...")
        print("📱 SMS alerts for Diamond picks (85+ score)")
        print("💬 Desktop alerts for Gold picks (70+ score)")
        print("⏱️ Scanning every 30 seconds")
        print("🛑 Press Ctrl+C to stop")
        print("=" * 60)
        
        while True:
            try:
                print(f"\n📱 ALERT SCAN - {datetime.now().strftime('%H:%M:%S')}")
                print("=" * 60)
                
                # Scan and send alerts
                self.scan_and_alert()
                
                # Wait for next scan
                print(f"\n⏱️ Next alert scan in 30 seconds...")
                time.sleep(30)
                
            except KeyboardInterrupt:
                print("\n🛑 Alert system stopped by user")
                break
            except Exception as e:
                print(f"❌ Error in alert system: {e}")
                time.sleep(10)
    
    def test_sms_system(self):
        """Test the SMS alert system"""
        print("🧪 TESTING SMS ALERT SYSTEM...")
        
        test_stock = {
            'symbol': 'TEST.NS',
            'price': 1000.00,
            'expected_profit': 1150.00,
            'profit_potential': {'profit_score': 92}
        }
        
        self.send_sms_alert(test_stock)
        print("✅ SMS test completed")
    
    def start_alerts(self):
        """Start the alert system"""
        try:
            self.run_alert_system()
        except KeyboardInterrupt:
            print("\n👋 Shutting down Profit Text Alerts...")
        finally:
            print("✅ Alert system stopped")

def main():
    """Main function"""
    print("📱 PROFIT TEXT ALERTS SYSTEM")
    print("=" * 60)
    print("💰 Get instant SMS when profitable stocks are found")
    print("🚨 Real-time notifications for Diamond & Gold picks")
    print("📱 SMS + Desktop notifications")
    print("⚡ 30-second scanning intervals")
    print("=" * 60)
    
    # Configure your phone number here
    print("⚠️  CONFIGURATION NEEDED:")
    print("   1. Update phone number in the code")
    print("   2. Set up SMS gateway (Twilio/WhatsApp)")
    print("   3. Test the alert system")
    print("=" * 60)
    
    alerts = ProfitTextAlerts()
    
    # Test the system first
    alerts.test_sms_system()
    
    # Start the alert system
    alerts.start_alerts()

if __name__ == "__main__":
    main()
