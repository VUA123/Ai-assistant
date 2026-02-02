import tkinter as tk
import ollama
import threading
import pyttsx3
import os
import time

MODEL = "phi"
MEMORY_FILE = "memory.txt"

SYSTEM_PROMPT = (
    "You are a helpful AI assistant. "
    "Do not repeat the user's sentence. "
    "Give direct, short answers."
)

# ---------- MEMORY ----------
def save_name(name):
    with open(MEMORY_FILE, "w") as f:
        f.write(name)

def load_name():
    if os.path.exists(MEMORY_FILE):
        return open(MEMORY_FILE).read().strip()
    return None

# ---------- VOICE ----------
voice_enabled = False

def speak(text):
    if not voice_enabled:
        return
    engine = pyttsx3.init()
    engine.setProperty("rate", 170)
    engine.say(text)
    engine.runAndWait()
    engine.stop()

# ---------- UI HELPERS ----------
ai_busy = False

def type_text(widget, text, delay=0.02):
    for ch in text:
        widget.insert(tk.END, ch)
        widget.update()
        time.sleep(delay)
    widget.insert(tk.END, "\n\n")
    widget.see(tk.END)

# ---------- AI ----------
def ask_ai_thread():
    global ai_busy
    ai_busy = True

    send_btn.config(state="disabled")

    user_text = input_box.get("1.0", tk.END).strip()
    input_box.delete("1.0", tk.END)

    if not user_text:
        ai_busy = False
        send_btn.config(state="normal")
        return

    # ---- WAKE WORD ----

    chat.insert(tk.END, f"You: {user_text}\n")

    lower = user_text.lower()

    if lower.startswith("my name is"):
        name = user_text.split("is", 1)[1].strip()
        save_name(name)
        reply = f"Okay, I will remember your name as {name}."

    elif "change my name" in lower and "to" in lower:
        name = user_text.split("to", 1)[1].strip()
        save_name(name)
        reply = f"Your name has been updated to {name}."

    elif "what is my name" in lower:
        name = load_name()
        reply = f"Your name is {name}." if name else "I don't know your name yet."

    else:
        name = load_name()
        context = f"The user's name is {name}." if name else ""

        response = ollama.chat(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT + " " + context},
                {"role": "user", "content": user_text}
            ],
            options={"temperature": 0.2}
        )

        reply = response["message"]["content"].strip()

    chat.insert(tk.END, "AI: ")
    type_text(chat, reply)

    threading.Thread(target=speak, args=(reply,)).start()

    ai_busy = False
    send_btn.config(state="normal")
    input_box.focus()

def ask_ai():
    if not ai_busy:
        threading.Thread(target=ask_ai_thread).start()

# ---------- KEY BINDINGS ----------
def on_enter(event):
    if ai_busy:
        return "break"
    ask_ai()
    return "break"

def on_shift_enter(event):
    input_box.insert(tk.INSERT, "\n")
    return "break"

def toggle_voice():
    global voice_enabled
    voice_enabled = voice_var.get()

# ---------- GUI ----------
root = tk.Tk()
root.title("Aira – AI Assistant")
root.geometry("540x620")

chat = tk.Text(root, height=25, width=62, state="normal")
chat.pack(pady=10)

input_box = tk.Text(root, height=4, width=60)
input_box.pack(pady=5)
input_box.focus()

input_box.bind("<Return>", on_enter)
input_box.bind("<Shift-Return>", on_shift_enter)

send_btn = tk.Button(root, text="Ask AI", command=ask_ai)
send_btn.pack(pady=5)

voice_var = tk.BooleanVar()
tk.Checkbutton(
    root,
    text="🔊 Allow AI to Speak",
    variable=voice_var,
    command=toggle_voice
).pack()

root.mainloop()
