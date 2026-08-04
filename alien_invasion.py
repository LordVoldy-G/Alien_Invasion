import sys
import pygame
from time import sleep

from settings import Settings
from ship import Ship
from bullet import Bullet
from alien import Alien
from game_stats import GameStats

class AlienInvasion:
    """Overall class to manage game assets and behavior."""

    def __init__(self):
        """Initialize the game, and create game resources."""
        pygame.init()
        self.settings = Settings()

        self.screen = pygame.display.set_mode((0,0), pygame.FULLSCREEN)
        self.settings.screen_width = self.screen.get_rect().width
        self.settings.screen_height = self.screen.get_rect().height
        pygame.display.set_caption("Alien Invasion")

        self.stats = GameStats(self)  # Create an instance to store game statistics

        self.clock = pygame.time.Clock()

        self.bg_color = self.settings.bg_color

        self.ship = Ship(self)
        self.bullets = pygame.sprite.Group()  # Create a group to hold bullets
        self.aliens = pygame.sprite.Group()  # Create a group to hold aliens

        self._create_fleet()  # Create the fleet of aliens

        self.game_active = True  # Start the game in an active state

    def run_game(self):
        """Start the main loop for the game."""
        while True:
            self._check_events()

            if self.game_active:
                self.ship.update()
                self._update_bullets()
                self._update_aliens()
              
            self._update_screen()
            self.clock.tick(60)  

    def _check_events(self):
        """Respond to keypresses and mouse events."""
        for event in pygame.event.get():    
            if event.type == pygame.QUIT:
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                self._check_keydown_events(event)
            elif event.type == pygame.KEYUP:
                self._check_keyup_events(event)

    def _check_keydown_events(self, event):
        """Respond to keypresses."""
        if event.key == pygame.K_d:
            self.ship.moving_right = True  # Move the ship to the right
        elif event.key == pygame.K_a:
            self.ship.moving_left = True  # Move the ship to the left
        elif event.key == pygame.K_SPACE:
            self._fire_bullet()  # Fire a bullet
        elif event.key == pygame.K_ESCAPE:
            sys.exit()  # Exit

    def _check_keyup_events(self, event):
        """Respond to key releases."""
        if event.key == pygame.K_d:
            self.ship.moving_right = False  # Stop moving the ship to the right
        elif event.key == pygame.K_a:
            self.ship.moving_left = False  # Stop moving the ship to the left

    def _fire_bullet(self):
        """Create a new bullet and add it to the bullets group."""
        if len(self.bullets) < self.settings.bullet_allowed:
            new_bullet = Bullet(self)
            self.bullets.add(new_bullet)

    def _update_bullets(self):
        """Update position of bullets and get rid of old bullets."""
        self.bullets.update()  # Update bullet positions

        # Get rid of bullets that have disappeared.
        for bullet in self.bullets.copy():
            if bullet.rect.bottom <= 0:
                self.bullets.remove(bullet)

        self._check_bullet_alien_collisions()  # Check for bullet-alien collisions

    def _check_bullet_alien_collisions(self):
        """Respond to collisions."""
        collisions = pygame.sprite.groupcollide(self.bullets, self.aliens, True, True)

        if not self.aliens:
            self.bullets.empty()  # Destroy existing bullets
            self._create_fleet()  # Create a new fleet of aliens

    def _create_alien(self, x_position, y_position):
        """Create a single alien and place it in the row."""
        new_alien = Alien(self)
        new_alien.x = x_position
        new_alien.rect.x = x_position
        new_alien.rect.y = y_position
        self.aliens.add(new_alien)

    def _create_fleet(self):
        """Create a fleet of aliens."""
        alien = Alien(self) 
        alien_width, alien_height = alien.rect.size

        current_x,current_y = alien_width, alien_height
        while current_y < (self.settings.screen_height - 3 * alien_height):
            while current_x < (self.settings.screen_width - 2 * alien_width):
                self._create_alien(current_x, current_y)
                current_x += alien_width * 2  # Move to the next position for the next alien
            current_x = alien_width
            current_y += alien_height * 2  # Move to the next row

    def _check_fleet_edges(self):
        """Respond appropriately if any aliens have reached an edge."""
        for alien in self.aliens.sprites():
            if alien.check_edges():
                self._change_fleet_direction()
                break

    def _change_fleet_direction(self):
        """Drop the entire fleet and change the fleet's direction."""
        for alien in self.aliens.sprites():
            alien.rect.y += self.settings.fleet_drop_speed
        self.settings.fleet_direction *= -1  # Change direction

    def _ship_hit(self):
        """Respond to the ship being hit by an alien."""
        if self.stats.ships_left > 0:
            self.stats.ships_left -= 1  # Decrement ships_left
            self.bullets.empty() 
            self.aliens.empty() 
    
            self._create_fleet()  
            self.ship.center_ship()  
    
            sleep(0.5)  # Pause
        else:
            self.stats.game_active = False 

    def _check_aliens_bottom(self):
        """Check if any aliens have reached the bottom of the screen."""
        for alien in self.aliens.sprites():
            if alien.rect.bottom >= self.settings.screen_height:
                self._ship_hit()  # Treat this the same as if the ship got hit
                break

    def _update_aliens(self):
        """Check if the fleet is at the edge, then update the positions."""
        self._check_fleet_edges()  # Check if any aliens have reached the edge of the screen
        self.aliens.update()  # Update alien positions

        if pygame.sprite.spritecollideany(self.ship, self.aliens):
            self._ship_hit()

        self._check_aliens_bottom()  # Check if any aliens have reached the bottom of the screen

    def _update_screen(self):
        """Update images on the screen, and flip to the new screen."""
        self.screen.fill(self.settings.bg_color)  # Redraw the screen during each pass through the loop.
        self.ship.blitme()  # Draw the ship
        for bullet in self.bullets.sprites():  # Draw all bullets
            bullet.draw_bullet()
        self.aliens.draw(self.screen)
        pygame.display.flip()

if __name__ == '__main__':
    # Make a game instance, and run the game.
    ai = AlienInvasion()
    ai.run_game()