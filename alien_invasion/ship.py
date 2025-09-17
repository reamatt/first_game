#Safest and cheapest way to start using game graphics is using a site like https://opengameart.org
#It'll also be easiest to use a bitmap file, since pygame loads bitmaps by default.
#Try to find a transparent background image
import pygame
from pygame.sprite import Sprite

class Ship(Sprite):

    def __init__(self, ai_game):
        #Initialize the shpi and set its starting position
        super().__init__()
        self.screen = ai_game.screen #assigns screen to an attribute of ship
        self.settings = ai_game.settings
        self.screen_rect = ai_game.screen.get_rect()

        #Load the ship image and get its rect
        self.image = pygame.image.load('images/ship.bmp') #we import the pygame module before defining its class
        self.rect = self.image.get_rect()

        #Start each new ship at the bottom center of the screen
        self.rect.midbottom = self.screen_rect.midbottom

        #Store a float for the ship's exact horizontal position
        self.x = float(self.rect.x)
        
        #Movement flag; start with a ship that's not moving
        self.moving_right = False
        self.moving_left = False

    def center_ship(self):
    #Center the ship on the screen
        self.rect.midbottom = self.screen_rect.midbottom
        self.x = float(self.rect.x)
        
    def update(self):
        #update the ship's position based on the movement flag
        #update the ship's x value, not the rect
        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.x += self.settings.ship_speed
        if self.moving_left and self.rect.left > 0:
            self.x -= self.settings.ship_speed

        self.rect.x = self.x

    def blitme(self):
        #Draw the ship at its current location
        self.screen.blit(self.image, self.rect)
        