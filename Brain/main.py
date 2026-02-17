from fastapi import FastAPI
from senses import BodySense
import firebase_admin
from firebase_admin import credentials, db
import threading
import time
import os
import requests 

# --- CONFIGURATION ---
DATABASE_URL = "https://mybioagent-default-rtdb.firebaseio.com/" # 🔴 CHECK THIS
KEY_PATH = "serviceAccountKey.json"
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL_NAME = "llama3.2:1b"

# --- 🧠 THE BRAIN'S RULEBOOK ---
# This teaches the AI to output "Action Codes" instead of just talking.
SYSTEM_PROMPT = """
You are an intelligent System Controller for a Windows PC. 
Analyze the user's intent. If they imply they want to open a specific tool, output ONLY the corresponding "Action Tag" from the list below. Do not say anything else.

[LIST OF TOOLS]
- If user wants music, songs, or audio -> Output: [[OPEN_SPOTIFY]]
- If user wants to browse, search, or internet -> Output: [[OPEN_GOOGLE]]
- If user wants to write notes, text, or jot down -> Output: [[OPEN_NOTEPAD]]
- If user wants to chat, message, or talk -> Output: [[OPEN_WHATSAPP]]
- If user wants to code, program, or develop -> Output: [[OPEN_VSCODE]]
- If user wants command line or terminal -> Output: [[OPEN_CMD]]
- If user wants to lock the computer -> Output: [[LOCK_SYSTEM]]

[DEFAULT]
- If the request is a normal question (e.g., "Why is sky blue?"), just answer it normally.
"""

app = FastAPI()
body = BodySense()

if not firebase_admin._apps:
    cred = credentials.Certificate(KEY_PATH)
    firebase_admin.initialize_app(cred, {'databaseURL': DATABASE_URL})

def ask_brain(user_input):
    """Sends the System Prompt + User Input to Llama"""
    try:
        # Combine instructions with user request
        full_prompt = f"{SYSTEM_PROMPT}\n\nUser: {user_input}\nAssistant:"
        
        payload = {
            "model": MODEL_NAME,
            "prompt": full_prompt,
            "stream": False
        }
        response = requests.post(OLLAMA_URL, json=payload)
        
        if response.status_code != 200: 
            return f"❌ Brain Error: {response.text}"
            
        return response.json()['response'].strip() # .strip() removes extra spaces
    except Exception as e:
        return f"Connection Error: {e}"

def nervous_system_loop():
    print("--- 🧠 INTENT SYSTEM ONLINE ---")
    
    while True:
        try:
            # 1. HEARTBEAT
            vitals = body.get_vitals()
            db.reference('agent_status').set(vitals)
            
            # 2. LISTEN FOR COMMANDS
            cmd_ref = db.reference('command_queue')
            command = cmd_ref.get()
            
            if command:
                print(f"\nUser: {command}")
                print("Thinking about intent...", end="\r")

                # --- STEP A: ASK THE BRAIN FIRST ---
                # We don't check keywords anymore. We ask the AI what to do.
                brain_reply = ask_brain(command)
                print(f"Brain Decided: {brain_reply}") 

                response_text = brain_reply # Default to whatever the AI said

                # --- STEP B: CHECK FOR ACTION TAGS ---
                # If the AI sent a secret code, we execute it.
                
                if "[[OPEN_SPOTIFY]]" in brain_reply:
                    os.system("start spotify:")
                    response_text = "I'm putting on some music for you."

                elif "[[OPEN_NOTEPAD]]" in brain_reply:
                    os.system("start notepad.exe")
                    response_text = "Opening your notepad."

                elif "[[OPEN_GOOGLE]]" in brain_reply:
                    os.system("start https://www.google.com")
                    response_text = "Opening Google."

                elif "[[OPEN_WHATSAPP]]" in brain_reply:
                    os.system("start whatsapp:")
                    response_text = "Opening WhatsApp."

                elif "[[OPEN_VSCODE]]" in brain_reply:
                    os.system("code")
                    response_text = "Happy coding! Opening VS Code."

                elif "[[OPEN_CMD]]" in brain_reply:
                    os.system("start cmd")
                    response_text = "Terminal launched."

                elif "[[LOCK_SYSTEM]]" in brain_reply:
                    response_text = "Locking up. Stay safe."
                    db.reference('agent_response').set(response_text)
                    time.sleep(1)
                    os.system("rundll32.exe user32.dll,LockWorkStation")

                # 3. Send the Result
                db.reference('agent_response').set(response_text)
                
                # 4. Clear the queue
                cmd_ref.set({}) 
            
            print(f"❤️ Pulse: {vitals.get('cpu', '?')} | 🧠 Waiting...", end="\r")
            
        except Exception as e:
            print(f"Error: {e}")
        
        time.sleep(2)

threading.Thread(target=nervous_system_loop, daemon=True).start()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)