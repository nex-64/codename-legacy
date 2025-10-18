import pygame
from pygame.locals import *
import os
import random
import pygame_menu
import pytmx
from pytmx.util_pygame import load_pygame









class App:
	def __init__(self):
		self._running = True
		self._screen = None
		self.size = self.weight, self.height = 320, 240
	def on_init(self):
		pygame.init()
		self._flags = pygame.RESIZABLE | pygame.SCALED
		self._screen = pygame.display.set_mode(self.size, self._flags)
		self.clock = pygame.time.Clock()
		self.dt = 0
		self.setup()
	def setup(self):
		self.icon = pygame.image.load(os.path.join('data', 'icon.png'))
		self.grass = pygame.image.load(os.path.join('data', 'grass.png')).convert()
		self.erlongl = pygame.image.load(os.path.join('data', 'erlong-sprites', 'sprite_0.png'))
		self.erlongd = pygame.image.load(os.path.join('data', 'erlong-sprites', 'sprite_1.png'))
		self.erlongr = pygame.image.load(os.path.join('data', 'erlong-sprites', 'sprite_2.png'))
		self.erlongu = pygame.image.load(os.path.join('data', 'erlong-sprites', 'sprite_3.png'))
		self.player_pos = pygame.Vector2(self._screen.get_width() / 2, self._screen.get_height() / 2)
		self.camera_pos = pygame.Vector2(0, 0)
		self.player_sprite = self.erlongd
		pygame.display.set_icon(self.icon)
		pygame.display.set_caption('MMO? alpha 0.0.1')
		self.font = pygame.font.SysFont(None, 16)
		self.player_coords = pygame.Vector2((self.camera_pos.x + self.player_pos.x),(self.camera_pos.y + self.player_pos.y))
	def on_event(self, event):
		if event.type == pygame.QUIT:
			self._running = False
	def on_loop(self):
		self.draw()
		self.dt = self.clock.tick(60) 
		pass
	def on_render(self):
	
		pass
	def on_cleanup(self):
		pygame.quit()
	def on_execute(self):
		if self.on_init() == False:
			self._running = False
		while self._running:
			for event in pygame.event.get():
				self.on_event(event)
			self.on_loop()
			self.on_render()
		self.on_cleanup()
	

	def draw(self):
		tmxdata = pytmx.load_pygame(os.path.join('data', 'terrain.tmx'))
		self._screen.fill("white")
		mapwidth = tmxdata.width
		mapheight = tmxdata.height
		self.rows = (mapwidth) 
		self.columns = (mapheight)
		for row in range(self.rows):
			for column in range(self.columns):
				tile = tmxdata.get_tile_image(row,column,0)
				if tile:
					self._screen.blit(tile, (row * 16 - self.camera_pos.x, column * 16 - self.camera_pos.y))
				tile = tmxdata.get_tile_image(row,column,1)
				if tile:
					self._screen.blit(tile, (row * 16 - self.camera_pos.x, column * 16 - self.camera_pos.y))
		self._screen.blit(self.player_sprite, self.player_pos)
		self.speed = 0.1
		self.keys = pygame.key.get_pressed()
		if self.keys[pygame.K_LSHIFT]:
			self.speed = self.speed * 2
		if self.keys[pygame.K_w]:
			self.player_pos.y -= self.speed * self.dt
			self.player_sprite = self.erlongu
		if self.keys[pygame.K_s]:
			self.player_pos.y += self.speed * self.dt
			self.player_sprite = self.erlongd
		if self.keys[pygame.K_a]:
			self.player_pos.x -= self.speed * self.dt
			self.player_sprite = self.erlongl
		if self.keys[pygame.K_d]:
			self.player_pos.x += self.speed * self.dt
			self.player_sprite = self.erlongr
		if self.player_pos.x > 270:
			self.camera_pos.x += self.speed * self.dt
			self.player_pos.x = 270
		if self.player_pos.x < 50:
			self.camera_pos.x -= self.speed * self.dt
			self.player_pos.x = 50
		if self.player_pos.y > 190:
			self.camera_pos.y += self.speed * self.dt
			self.player_pos.y = 190
		if self.player_pos.y < 50:
			self.camera_pos.y -= self.speed * self.dt
			self.player_pos.y = 50
		self.player_pos = pygame.Vector2(round(self.player_pos.x), round(self.player_pos.y))
		self.camera_pos = pygame.Vector2(round(self.camera_pos.x), round(self.camera_pos.y))
		self.player_coords = pygame.Vector2((self.camera_pos.x + self.player_pos.x),(self.camera_pos.y + self.player_pos.y))
		self.coords = str(self.player_coords)
		debug_menu = self.font.render(self.coords, True, (255,255,255), (0,0,0))
		self._screen.blit(debug_menu, (0,0))	
		pygame.display.flip()


if __name__ == "__main__" :
    theApp = App()
    theApp.on_execute()

pygame.quit()
