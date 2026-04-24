import os
import json
import nltk
import ssl
from themes import WeatherForecast, BusTram, FindRestaurant

# --- MAC SSL FIX FOR NLTK DOWNLOAD ---
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context
# -------------------------------------

# Automatically download NLTK data if missing
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    print("Downloading required language data...")
    nltk.download('punkt')
    nltk.download('punkt_tab')
from nltk.tokenize import word_tokenize

def load_data(filename="data.json"):
    current_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(current_dir, filename)
    with open(file_path, "r") as file:
        return json.load(file)

def dialogue_system():
    data = load_data()
    # Instantiate themes ONCE to hold their state
    themes = [WeatherForecast(data), BusTram(data), FindRestaurant(data)]
    active_theme = None

    print("\n=======================================================")
    print("[Nexus] Good day! I am Nexus. I can help you with:")
    print("        - Weather forecasts\n        - Finding a restaurant\n        - Bus & Tram schedules")
    print("        (Type 'exit' to quit at any time)")
    print("=======================================================\n")

    while True:
        user_input = input("[You]: ")
        if user_input.lower() in ['exit', 'quit']:
            print("[Nexus] Goodbye! Have a great day.")
            break

        input_list = [s.lower() for s in word_tokenize(user_input)]
        
        # 1. Score all themes to check if the user is changing the subject
        scores = [(theme, theme.calculate_score(input_list)) for theme in themes]
        best_theme, max_score = max(scores, key=lambda x: x[1])

        # 2. Context Switching Logic
        if max_score > 0 and best_theme != active_theme:
            # The user triggered a NEW theme. Switch to it!
            if active_theme is not None:
                print(f"[Nexus] Oh, changing the subject! Let's look at {type(best_theme).__name__} instead.")
                active_theme.reset() # Wipe the old frame clean
                
            active_theme = best_theme
            active_theme.first(input_list)
            
        elif active_theme is not None:
            # The user is continuing the current conversation
            active_theme.process_follow_up(user_input)
            
        else:
            print("[Nexus] I'm not quite sure what you mean. I can help with weather, transport, or food!")

        # 3. Clean up if the task is finished
        if active_theme and active_theme.is_complete():
            active_theme.reset()
            active_theme = None # Ready for a brand new conversation

if __name__ == "__main__":
    dialogue_system()