import os
import subprocess
from telegram.ext import Updater, MessageHandler, Filters

TOKEN = "8419025231:AAFdAVLJaBUEo1Js5qoPLE8rOvuSB6EUJlw"

def install_missing_libs(code_path):
    with open(code_path, "r") as f:
        lines = f.readlines()

    modules = []
    for line in lines:
        if line.startswith("import ") or line.startswith("from "):
            parts = line.replace(",", " ").split()
            if parts[0] == "import":
                modules.append(parts[1])
            elif parts[0] == "from":
                modules.append(parts[1])

    modules = list(set(modules))

    for m in modules:
        print(f"Installing: {m}")
        try:
            subprocess.run(["pip", "install", m], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except:
            pass


def handle_python_file(update, context):
    file = update.message.document

    if not file.file_name.endswith(".py"):
        update.message.reply_text("Bhai sirf .py file send karo.")
        return

    file_path = f"received/{file.file_name}"
    os.makedirs("received", exist_ok=True)

    file.get_file().download(file_path)

    update.message.reply_text("File mil gayi ✔\nAb modules install kar raha hoon...")

    install_missing_libs(file_path)

    update.message.reply_text("Modules install ho gaye ✔\nAb code run kar raha hoon...")

    try:
        output = subprocess.check_output(["python3", file_path], stderr=subprocess.STDOUT, timeout=20)
        update.message.reply_text(f"Output:\n{output.decode()}")
    except subprocess.CalledProcessError as e:
        update.message.reply_text(f"Error:\n{e.output.decode()}")
    except subprocess.TimeoutExpired:
        update.message.reply_text("❌ Code ne bahut time liya (20 sec limit).")
    except Exception as e:
        update.message.reply_text(f"Error: {str(e)}")


updater = Updater(TOKEN, use_context=True)
dp = updater.dispatcher

dp.add_handler(MessageHandler(Filters.document, handle_python_file))

updater.start_polling()
print("Bot is running...")
updater.idle()
