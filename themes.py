from nltk.tokenize import word_tokenize

class Theme:
    def __init__(self):
        self.context = {}
        self.complete = False
        
    def calculate_score(self, word_dict, input_list):
        return sum(word_dict.get(word, 0) for word in input_list)
        
    def first(self, input_list):
        pass
        
    def is_complete(self):
        return self.complete
        
    def process_follow_up(self, user_input):
        pass
        
    def reset(self):
        self.context = {}
        self.complete = False

class WeatherForecast(Theme):
    def __init__(self, data):
        super().__init__()
        self.matching_words = {"weather": 1, "forecast": 1, "temperature": 0.9, "downfall": 0.9}
        self.data = data.get("weather", {})
        self.FRAME_day = None

    def calculate_score(self, input_list):
        return super().calculate_score(self.matching_words, input_list)

    def first(self, input_list):
        for word in input_list:
            if word in self.data:
                self.FRAME_day = word
                break
        if self.FRAME_day:
            print(f"[Nexus] The weather {self.FRAME_day} is {self.data.get(self.FRAME_day)}.")
            self.complete = True
        else:
            print("[Nexus] Which weekday did you need the weather forecast for?")

    def process_follow_up(self, user_input):
        input_list = word_tokenize(user_input.lower())
        for word in input_list:
            if word in self.data:
                self.FRAME_day = word
                print(f"[Nexus] Okay, the weather on {self.FRAME_day.capitalize()} is {self.data.get(self.FRAME_day)}.")
                self.complete = True
                return
        print("[Nexus] I didn't quite catch the day. Could you clarify what weekday you meant?")
        
    def reset(self):
        super().reset()
        self.FRAME_day = None

class FindRestaurant(Theme):
    def __init__(self, data):
        super().__init__()
        self.matching_words = {"restaurant": 1, "food": 0.9, "eat": 0.5, "booking": 0.5, "hungry": 0.8}
        self.data = data.get("restaurants", {})
        self.HISTORY_cheap = None
        self.FRAME_cuisine = None

    def calculate_score(self, input_list):
        return super().calculate_score(self.matching_words, input_list)

    def first(self, input_list):
        if "cheap" in input_list: self.HISTORY_cheap = True
        elif "expensive" in input_list: self.HISTORY_cheap = False
            
        for word in input_list:
            if word in self.data.keys():
                self.FRAME_cuisine = word
                break
                
        if self.FRAME_cuisine:
            self.recommend_restaurant()
        else:
            print("[Nexus] What type of cuisine are you interested in? (Italian, Sushi, Vegan, etc.)")

    def process_follow_up(self, user_input):
        input_list = word_tokenize(user_input.lower())
        for word in input_list:
            if word in self.data.keys():
                self.FRAME_cuisine = word
                self.recommend_restaurant()
                return
        print("[Nexus] I didn't catch the cuisine. What kind of food are you looking for?")

    def recommend_restaurant(self):
        restaurant_choice = self.data.get(self.FRAME_cuisine, None)
        if restaurant_choice:
            if self.HISTORY_cheap is not None:
                if self.HISTORY_cheap: print(f"[Nexus] I recommend the budget-friendly {restaurant_choice}.")
                else: print(f"[Nexus] I recommend the upscale {restaurant_choice}.")
            else:
                print(f"[Nexus] I highly recommend {restaurant_choice}.")
            self.complete = True
        else:
            print("[Nexus] I could not find a restaurant for that cuisine.")
            
    def reset(self):
        super().reset()
        self.HISTORY_cheap = None
        self.FRAME_cuisine = None

class BusTram(Theme):
    def __init__(self, data):
        super().__init__()
        self.matching_words = {"tram": 1, "bus": 1, "travel": 0.6, "stop": 0.5, "ticket": 0.8}
        self.data = data.get("bus_tram", {})
        self.FRAME_from = None
        self.FRAME_to = None
        self.FRAME_time = None 
        self.possible_stops = {"centralstationen", "chalmers", "korsvagen"}
        self.possible_times = {"morning", "lunch", "afternoon"}

    def calculate_score(self, input_list):
        return super().calculate_score(self.matching_words, input_list)

    def parse_tokens(self, tokens):
        for token in tokens:
            if token in self.possible_times: self.FRAME_time = token
            
        found_stops = [token for token in tokens if token in self.possible_stops]
        if found_stops:
            if not self.FRAME_from: self.FRAME_from = found_stops[0]
            for stop in found_stops:
                if stop != self.FRAME_from:
                    self.FRAME_to = stop
                    break

    def first(self, input_list):
        self.parse_tokens(input_list)
        if not self.FRAME_from:
            print("[Nexus] Where are you traveling from?")
            return
        if not self.FRAME_to:
            print("[Nexus] Where are you traveling to?")
            return
        if not self.FRAME_time:
            print("[Nexus] When are you traveling? (morning, lunch, afternoon)")
            return
        self.check_schedule()

    def process_follow_up(self, user_input):
        tokens = [t.lower() for t in word_tokenize(user_input)]
        self.parse_tokens(tokens)

        if not self.FRAME_from:
            print("[Nexus] Where are you traveling from?")
            return
        if not self.FRAME_to:
            print("[Nexus] Where are you traveling to?")
            return
        if not self.FRAME_time:
            print("[Nexus] When are you traveling? (morning, lunch, afternoon)")
            return
        self.check_schedule()
        
    def check_schedule(self):
        schedule = self.data.get(self.FRAME_time, {}).get(self.FRAME_from, {}).get(self.FRAME_to)
        if schedule:
            print(f"[Nexus] The next {self.FRAME_time} vehicle from {self.FRAME_from.capitalize()} to {self.FRAME_to.capitalize()} is at {schedule}.")
            self.complete = True
        else:
            print("[Nexus] I couldn't find a schedule for that specific route.")
            self.complete = True # End it so it doesn't get stuck
            
    def reset(self):
        super().reset()
        self.FRAME_from = None
        self.FRAME_to = None
        self.FRAME_time = None