import pygame
from pygame.locals import *
import pygame_menu
import game

class Menu():
    def __init__(self):
        self.running = True
        self.name = 'Erlong'
        self._screen = None
        self.size = self.weight, self.height = 320, 240
       	pygame.init()
       	self._flags = pygame.RESIZABLE | pygame.SCALED 
       	self._screen = pygame.display.set_mode(self.size, self._flags, depth = 8)
       	self.menu = pygame_menu.Menu('Welcome', 320, 240,
                      theme=pygame_menu.themes.THEME_BLUE)
       	self.menu.add.text_input('Name :', default='Erlong', onchange = self.set_name)

        self.menu.add.button('Play', self.start_game)
        self.menu.add.button('Quit', pygame_menu.events.EXIT)
    def mainmenu(self):
        if self.running:
            pass

        while self.running:
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                    pygame.quit()
                    exit()
            self.menu.update(events)
            try:
                self.menu.draw(self._screen)
                pygame.display.update()
            except:
                pass

        pygame.quit()
    def start_game(self):
        self.running = False
        app = game.App(True, self._screen, self.size)
        app.on_init()
        app.setup(self.name)
        app.on_execute()


    def set_name(self, value):
        self.name = value
    def on_quit(self):
        self.running = False
        pygame.quit()