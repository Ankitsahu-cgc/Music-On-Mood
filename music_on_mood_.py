import pyttsx3
import speech_recognition as sr
from textblob import TextBlob
import pywhatkit
import sqlite3
import tkinter as tk
from tkinter import messagebox
import datetime
import random
import webbrowser
import openai
import sys
sys.stdout.reconfigure(encoding='utf-8')



# 🔹 Initialize text-to-speech engine
engine = pyttsx3.init()

# 🔹 Database Setup (Stores user memory)
conn = sqlite3.connect("jarvis_memory.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        name TEXT PRIMARY KEY, 
        last_mood TEXT, 
        last_interaction TEXT
    )
""")
conn.commit()

# 🔹 OpenAI API Key (Optional)
OPENAI_API_KEY = "your-api-key-here"  # Replace with your OpenAI API key
openai.api_key = OPENAI_API_KEY

# 🔹 Mood-based Background Music
mood_music = {
    "happy": "Phir Se Ud Chala - Rockstar",
    "sad": "Choo Lo - The Local Train",
    "neutral": "Lo-Fi Chill Mix"
}

# 🔹 Speak Function
def speak(text):
    """Convert text to speech"""
    engine.say(text)
    engine.runAndWait()

# 🔹 Speech Recognition
def recognize_speech():
    """Convert speech to text using Google Speech Recognition"""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)
        print("Listening...")
        try:
            audio = recognizer.listen(source)
            user_input = recognizer.recognize_google(audio)
            print(f"You: {user_input}")
            return user_input.lower()
        except sr.UnknownValueError:
            print("Sorry, I couldn't understand. Please try again.")
            return ""
        except sr.RequestError:
            print("Could not request results. Check your internet connection.")
            return ""

# 🔹 Sentiment Analysis for Mood Detection
def analyze_mood(text):
    """Analyze sentiment and return mood"""
    sentiment = TextBlob(text).sentiment.polarity
    if sentiment > 0.2:
        return "happy"
    elif sentiment < -0.2:
        return "sad"
    else:
        return "neutral"

# 🔹 Store User Data
def remember_user(name, mood):
    """Store user name and last mood in database"""
    cursor.execute("SELECT * FROM users WHERE name=?", (name,))
    user = cursor.fetchone()
    
    if user:
        cursor.execute("UPDATE users SET last_mood=?, last_interaction=? WHERE name=?", 
                       (mood, datetime.datetime.now(), name))
    else:
        cursor.execute("INSERT INTO users VALUES (?, ?, ?)", (name, mood, datetime.datetime.now()))
    
    conn.commit()

# 🔹 Retrieve Last Known Mood
def get_last_mood(name):
    """Retrieve last known mood of the user"""
    cursor.execute("SELECT last_mood FROM users WHERE name=?", (name,))
    user = cursor.fetchone()
    return user[0] if user else "neutral"

# 🔹 Function to play music based on mood
def play_mood_music(mood):
    """Play a song based on detected mood"""
    if mood in mood_music:
        song = mood_music[mood]
        print(f"🎵 Playing {song} for mood: {mood}")
        pywhatkit.playonyt(song)  # Open YouTube and play the song
    else:
        print("No specific song found for this mood.")

# 🔹 Generate Smarter Responses (Optional)
def generate_smart_response(user_input):
    """Generate a response using OpenAI GPT"""
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": user_input}]
        )
        return response["choices"][0]["message"]["content"]
    except Exception as e:
        return "I'm sorry, I couldn't process that request."

# 🔹 Personalized Conversation Handling
def get_personalized_response(user_input, name):
    """Generate responses based on user's mood"""
    mood = analyze_mood(user_input)
    remember_user(name, mood)

    responses = {
        "happy": [
            "You sound happy today! What's the good news?",
            "Happiness detected! How was your day?",
            "I love hearing happy voices! Tell me more!"
        ],
        "sad": [
            "I'm here for you. playing song as per your mood?",
            
        ],
        "neutral": [
            "Alright! What’s on your mind?",
            "I'm here to assist you. How can I help?",
            "Hey there! Need anything?"
        ]
    }

    follow_ups = {
        "happy": ["What made you happy today?", "Want to share the good news?"],
        "sad": ["Want to talk about why are you sad?"],
        "neutral": ["How was your day?", "Do you need help with something?"]
    }

    response = random.choice(responses[mood])
    follow_up = random.choice(follow_ups[mood])

    # 🎵 Play music based on detected mood
    play_mood_music(mood)

    return response, follow_up

# 🔹 Main Jarvis AI Function
def jarvis(name):
    """Main function to run Jarvis AI"""
    speak(f"Hello {name}! I am Jarvis. How can I assist you today?")

    while True:
        user_input = recognize_speech()
        
        if user_input == "":
            continue
        
        if "exit" in user_input or "bye" in user_input:
            speak(f"Goodbye {name}! Have a great day.")
            break
        
        elif "how are you" in user_input:
            speak(f"I am fine {name}! Thank you.")

        elif "what is" in user_input or "who is" in user_input:
            response = generate_smart_response(user_input)
            speak(response)
            print(f"Jarvis: {response}")

        else:
            response, follow_up = get_personalized_response(user_input, name)
            print(f"Jarvis: {response}")
            speak(response)

            print(f"Jarvis: {follow_up}")
            speak(follow_up)
        
            user_reply = recognize_speech()
            if user_reply:
                print(f"You: {user_reply}")
                speak("Got it!")

# 🔹 GUI for User Login
def start_jarvis():
    user_name = name_entry.get().strip()
    if not user_name:
        messagebox.showerror("Error", "Please enter your name")
        return
    
    root.destroy()
    jarvis(user_name)

# 🔹 GUI Window
root = tk.Tk()
root.title("Jarvis AI")
root.geometry("350x250")

tk.Label(root, text="Enter Your Name:", font=("Arial", 12)).pack(pady=10)
name_entry = tk.Entry(root, font=("Arial", 12))
name_entry.pack(pady=5)

tk.Button(root, text="Start Jarvis", command=start_jarvis, font=("Arial", 12)).pack(pady=20)
root.mainloop()
