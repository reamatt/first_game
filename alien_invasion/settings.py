#Lets create a Settings module with a class called Settings that stores all settings values in one place

class Settings:
    #A class to store all settings for Alien Invasion
    def __init__(self):
        #Initialize game's settings
        #screen settings
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (230, 230, 230)
        #ship settings
        self.ship_speed = 1.5
        self.ship_limit = 3
        #bullet settings
        self.bullet_speed = 2.5
        self.bullet_width = 3
        self.bullet_height = 15
        self.bullet_color = (139, 0, 0) #This is a light red bullet
        self.bullets_allowed = 150
        #Alien Settings
        self.alien_speed = 1.0
        self.fleet_drop_speed = 10
        #Fleet direction of 1 represents right; -1 represents left
        self.fleet_direction = 1
        #How quickly the game speeds up
        self.speedup_scale = 1.1
        #How quickly point values increase
        self.score_scale = 1.5
        
        self.initialize_dynamic_settings()
        #scoring settings


    def initialize_dynamic_settings(self):
        #initialize settings that change throughout the game
        self.ship_speed = 1.5
        self.bullet_speed = 2.5
        self.alien_speed = 1.0

        #scoring settings
        self.alien_points = 50

        #fleet direction of 1 represents right; -1 represents left
        self.fleet_direction = 1

    def increase_speed(self):
        #Increase speed settings
        self.ship_speed *= self.speedup_scale
        self.bullet_speed *= self.speedup_scale
        self.alien_speed *= self.speedup_scale

        self.alien_points = int(self.alien_points * self.score_scale)