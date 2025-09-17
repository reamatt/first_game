import sys
from time import sleep

import pygame

from settings import Settings
from game_stats import GameStats
from scoreboard import Scoreboard
from button import Button
from ship import Ship
from bullet import Bullet
from alien import Alien

#Make an AlienInvasion class
#This will be the overall class to manage game assets and behavior
class AlienInvasion:

    def __init__(self):
        #Initialize the game, and create game resources
        pygame.init()
        #Controlling the frame rate --
        #We'll make a clock that ticks once on every passthrough of the game loop. Any time the loop ticks faster than the defined rate, 
        #the Pygame will calculate the correct amount of time to pause so the game runs at a consistent rate
        self.clock = pygame.time.Clock()
        self.settings = Settings() #creates an instance of settings and assigns it to self.settings

        self.screen = pygame.display.set_mode((1200, 800))
        
        #The object in self.screen is called a surface -- a part of the game where a game element can be displayed
        #This surface will be redrawn on every passthrough of the loop, so it can be changed by user input
        pygame.display.set_caption("Cat Defense") # Sets the text in the bar at the top of the screen


        #Create an instance to store the game stats and create a scoreboard
        self.stats = GameStats(self)
        self.sb = Scoreboard(self)

        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()
        self.aliens = pygame.sprite.Group()

        self._create_fleet()

        #Start alien invasion in an inactive state
        self.game_active = False
        
        #Make the Play button
        self.play_button = Button(self, "Play")

    def run_game(self): #The game is controlled by this method which runs continually. It detects QUIT events as well so the user can exit
        #the program.
        
        #Start the main loop for the game.
        while True:
            self._check_events()
            
            if self.game_active: 
                self.ship.update() #updates ship movements
                self._update_bullets() #updates position of bullet on each passthrough the while loop
                self._update_aliens()
            #Redraw the screen during each passthrough the loop and fill with the gray background
            self._update_screen()
            #This continually displays the latest version of game elements and hides old ones to create the illusion of a smooth 
            #flowing game
            self.clock.tick(60) #This means the loop will do its best to keep the frame rate 60 per second
    
    def _check_events(self):
        #Respond to keypresses and mouse events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                self._check_play_button(mouse_pos)

    def _check_play_button(self, mouse_pos):
        """Start a new game when the player clicks Play."""
        button_clicked = self.play_button.rect.collidepoint(mouse_pos)
        if button_clicked and not self.game_active:
            #Reset all the game settings
            self.settings.initialize_dynamic_settings()
            #Reset all game stats
            self.stats.reset_stats()
            self.sb.prep_score()
            self.sb.prep_level()
            self.sb.prep_ships()
            self.game_active = True
            # Get rid of any remaining bullets and aliens.
            self.bullets.empty()
            self.aliens.empty()
            # Create a new fleet and center the ship.
            self._create_fleet()
            self.ship.center_ship()

            # Hide the mouse cursor.
            pygame.mouse.set_visible(False)
    
    def _check_keydown_events(self, event):
        #Respond to keypresses
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = True
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = True
        elif event.key == pygame.K_q:
            sys.exit()
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()
    
    def _check_keyup_events(self, event):
        #Responds to key releases
        if event.key == pygame.K_RIGHT:
            self.ship.moving_right = False
        elif event.key == pygame.K_LEFT:
            self.ship.moving_left = False

    def _fire_bullet(self):
        #Create a new bullet and add it to the bullets group
        if len(self.bullets) < self.settings.bullets_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _update_aliens(self):
        self._check_fleet_edges()
        self.aliens.update()
        #Look for aliens hitting bottom of the screen
        self._check_aliens_bottom()

        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()
    
    def _update_bullets(self):
        #Get rid of bullets that have disappeared
        self.bullets.update()
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()

    def _check_bullet_alien_collisions(self):
        #Check for any bullets that have hit aliens
        #If so, get rid of bullet and alien
        collisions = pygame.sprite.groupcollide(
            self.bullets, self.aliens, True, True)
        
        if collisions:
            for aliens in collisions.values():
                self.stats.score += self.settings.alien_points * len(aliens)
            self.sb.prep_score()
            self.sb.check_high_score()
            
        if not self.aliens:
            #Destroy all existing bullets and create a new fleet
            self.bullets.empty()
            self._create_fleet()
            self.settings.increase_speed()

            #Increase level
            self.stats.level += 1
            self.sb.prep_level()
        # print(len(self.bullets)) -- used this for verifying that bullets were being deleted when they left the screen

    def _ship_hit(self):
    #Respond to the ship being hit by an alien
    #Decrement ships_left
        if self.stats.ships_left > 0:
            self.stats.ships_left -=1
            self.sb.prep_ships()
            #Get rid of any remaining bullets and aliens
            self.bullets.empty()
            self.aliens.empty()

            #Create a new fleet and center the ship
            self._create_fleet()
            self.ship.center_ship()
    
            #Pause game
            sleep(1.0)
        else:
            self.game_active = False
            pygame.mouse.set_visible(True)

    
    def _create_fleet(self):
        #Create the fleet of aliens
        alien = Alien(self)
        alien_width, alien_height = alien.rect.size

        current_x, current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += 2 * alien_width

            #When you finished a new row of aliens, reset the x value and increment y
            current_x = alien_width
            current_y += 2 * alien_height

    def _create_alien(self, x_position, y_position):
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)

    def _check_fleet_edges(self):
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        #Drop the entire fleet and change the fleet's direction
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1

    def _check_aliens_bottom(self):
    #Check if any aliens have reached the bottom of the screen
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                #Treat this the same as if the ship got hit
                self._ship_hit()
                break
        
    def _update_screen(self):
        #Update images on the screen and flip to the new screen
        self.screen.fill(self.settings.bg_color)
        for bullet in self.bullets.sprites():
            bullet.draw_bullet()
        self.ship.blitme()
        self.aliens.draw(self.screen)

        #Draw score info
        self.sb.show_score()

        #Draw the play button if the game is inactve
        if not self.game_active:
            self.play_button.draw_button()

        pygame.display.flip()

if __name__ == '__main__':
    #Make a game instance and run the game
    ai = AlienInvasion()
    ai.run_game() #This means that an instance is created of the game when the Alien Invasion game is ran.