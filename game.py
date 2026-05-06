import pygame
from pygame.locals import *
import os
import random
import pygame_menu
import pytmx
from pytmx.util_pygame import load_pygame
import menu



class App:
	def __init__(self, running, screen, size):
		self._running = running
		self._screen = screen
		self.size = self.weight, self.height = size
		pass

	def on_init(self):
		#pygame.init()
		#self._flags = pygame.RESIZABLE | pygame.SCALED 
		#self._screen = pygame.display.set_mode(self.size, self._flags, depth = 8)
		self.clock = pygame.time.Clock()
		self.dt = 0
	def setup(self, name):
		self.display_pos = pygame.Vector2(0, 0)
		self.speed = 0
		self.icon = pygame.image.load(os.path.join('data', 'icon.png'))
		self.grass = pygame.image.load(os.path.join('data', 'grass.png'))
		#self.erlongl = pygame.image.load(os.path.join('data', 'erlong-sprites', 'sprite_0.png'))
		self.erlongd = pygame.image.load(os.path.join('data', 'erlong-sprites', 'sprite_1.png'))
		#self.erlongr = pygame.image.load(os.path.join('data', 'erlong-sprites', 'sprite_2.png'))
		#self.erlongu = pygame.image.load(os.path.join('data', 'erlong-sprites', 'sprite_3.png'))
		self.player_pos = pygame.Vector2(self._screen.get_width() / 2, self._screen.get_height() / 2)
		self.camera_pos = pygame.Vector2(0, 0)
		#self.player_sprite = self.erlongd
		pygame.display.set_icon(self.icon)
		pygame.display.set_caption('MMO? alpha 0.0.2')
		self.font = pygame.font.Font((os.path.join('data', 'fonts', 'alagard.ttf')), 16)
		self.player_coords = pygame.Vector2((self.camera_pos.x + self.player_pos.x),(self.camera_pos.y + self.player_pos.y))
		self.cameralock_x = False
		self.cameralock_y = False
		self.player_rect = pygame.Rect(50, 50, 32, 32)
		self.lock_movement = 0
		self.player = pygame.sprite.GroupSingle()
		self.player_sprite = Player(self.display_pos, self.erlongd)
		self.player.add(self.player_sprite)
		self.player_sprite.name = name
		self.player.draw(self._screen)
		self.enemies = pygame.sprite.Group()
		self.spells = pygame.sprite.Group()
		self.enemy1 = Enemy((200, 200), self.erlongd)
		self.enemies.add(self.enemy1)
		self.tmxdata = pytmx.load_pygame(os.path.join('data', 'terrain.tmx'))
		self.mapwidth = self.tmxdata.width
		self.mapheight = self.tmxdata.height
		self.last_hit_time = 0
		self.lockout = 0
	def on_event(self, event):
		if event.type == pygame.QUIT:
			self._running = False
	def on_loop(self):
		#try:
		if self._running == True:

			self.camera()
			self.dt = self.clock.tick(60)


		#except Exception as e:
		#	print(e)
		#	pygame.quit()
		#pass
	def on_render(self):
		self.draw()
		self.enemies_update()
		self.spells.update()
		pygame.display.flip()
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

		self.current_row = (int(self.player_pos.x / 16))
		self.current_column = (int(self.player_pos.y / 16))
		self._screen.fill("white")

		self.rows = (self.mapwidth) 
		self.columns = (self.mapheight)
		for row in range(self.rows):
			for column in range(self.columns):
				tile = self.tmxdata.get_tile_image(row,column,0)
				if tile:
					self._screen.blit(tile, (row * 16 - self.camera_pos.x, column * 16 - self.camera_pos.y))
				tile = self.tmxdata.get_tile_image(row,column,1)
				if tile:
					self._screen.blit(tile, (row * 16 - self.camera_pos.x, column * 16 - self.camera_pos.y))
		self.display_pos = self.player_pos - self.camera_pos
		#self._screen.blit(self.player_sprite, self.display_pos)



		self.current_tile = self.player_pos / 16
		self.tile_pos = pygame.Vector2(self.player_pos.x - (self.current_row * 16), self.player_pos.y - (self.current_column * 16))
		self.move()
		for column in range(self.columns):
			for row in range(self.rows):
				tile = self.tmxdata.get_tile_image(row, column, 2)
				tileprops = self.tmxdata.get_tile_properties(row,column,2)
				if column == self.current_column:
					self.player.update(self.display_pos)
					self.player.draw(self._screen)
				if tile:
					self._screen.blit(tile, (row * 16 - self.camera_pos.x, column * 16 - self.camera_pos.y))
		self.hud = pytmx.load_pygame(os.path.join('data', 'hud.tmx'))
		for column in range(15):
			for row in range(20):
				tile = self.hud.get_tile_image(row, column, 0)
				if tile:
					self._screen.blit(tile, (row * 16, column * 16))
		name = self.font.render((str(self.player_sprite.name)), False, (0,0,0))
		level = Text(self.font, ('Lvl: ') + str(self.player_sprite.level), self._screen, (0,0,0), False, (100, 216))

		health = Text(self.font, ('HP: ')+str(self.player_sprite.hp), self._screen, (0,0,0), False, (180, 216))
		self.spells.draw(self._screen)
		
		#health = pygame.draw.rect(self._screen, (self.player))
		self._screen.blit(name, (20, 216))

		

	def move(self):


		self.facing_x = 0
		self.facing_y = 0
		self.speed = 0.05
		if self.lock_movement == 1:
			self.lock_movement = self.lock_movement - 0.1
			self.speed = 0
		self.keys = pygame.key.get_pressed()
		self.x_velocity = 0
		self.y_velocity = 0
		if self.keys[pygame.K_LSHIFT]:
			self.speed = self.speed * 2
		if self.keys[pygame.K_w]:
			self.y_velocity -= self.dt * self.speed
			#self.player_sprite = self.erlongu
			self.facing_y = -1
		if self.keys[pygame.K_s]:
			self.y_velocity += self.dt * self.speed
			#self.player_sprite = self.erlongd
			self.facing_y = 1
		if self.keys[pygame.K_a]:
			self.x_velocity -= self.dt * self.speed
			#self.player_sprite = self.erlongl
			self.facing_x = -1
		if self.keys[pygame.K_d]:
			self.x_velocity += self.dt * self.speed
			#self.player_sprite = self.erlongr
			self.facing_x = 1
		if self.keys[pygame.K_e]:
			self.spell = Spell(self.player_pos, self.erlongd, self.player_sprite.facing)
			self.spells.add(self.spell)



		sprcol = pygame.sprite.spritecollide(self.player_sprite, self.enemies, False, collided = None)
		current_time = pygame.time.get_ticks()
		self.hit_cooldown_time = 100
		self.movement_lockout = 200
		#print (str(sprcol))
		if current_time - self.last_hit_time <= self.hit_cooldown_time:
			self.knockback /= 1.25
			self.x_velocity = self.knockback.x 
			self.y_velocity = self.knockback.y
			self.lockout = current_time
		elif current_time - self.lockout <= self.movement_lockout:
			self.x_velocity = 0
			self.y_velocity = 0

		elif sprcol:
			
			for enemy in self.enemies:
				check_spr = pygame.sprite.collide_rect(enemy, self.player_sprite)
				if check_spr:
					#print (str(enemy), str(enemy.pos))
					self.knockback = (self.player_pos - enemy.pos).normalize() * 5

					self.x_velocity = self.knockback.x
					self.y_velocity = self.knockback.y
					self.last_hit_time = current_time
					self.player_sprite.hp -= 10
					if self.player_sprite.hp <=0:
						self.player_sprite.kill()

			

		self.x_velocity = round(self.x_velocity)
		self.y_velocity = round(self.y_velocity)
		next_pos = self.player_pos + (self.x_velocity, self.y_velocity)
		next_tile = next_pos / 16
		try:
			colcheck = self.tmxdata.get_tile_gid(next_tile.x, next_tile.y, 1)
		except:
			colcheck = 1
		if colcheck != 0 and colcheck != 1:
			if self.x_velocity > 0 and next_tile.x != self.current_tile.x and next_tile.y == self.current_tile.y:
				self.player_pos.x = (int(next_tile.x) * 16) - 1
			if self.x_velocity < 0 and next_tile.x != self.current_tile.x and next_tile.y == self.current_tile.y:
				self.player_pos.x = (int(next_tile.x) * 16) + 16
			if self.y_velocity > 0 and next_tile.y != self.current_tile.y and next_tile.x == self.current_tile.x:
				self.player_pos.y = self.player_pos.y + (15 - self.tile_pos.y)
			if self.y_velocity < 0 and next_tile.y != self.current_tile.y and next_tile.x == self.current_tile.x:
				self.player_pos.y = self.player_pos.y - self.tile_pos.y
			if self.tmxdata.get_tile_gid(next_tile.x, self.current_tile.y, 1) == 0:
				self.player_pos.x = next_pos.x
			if self.tmxdata.get_tile_gid(self.current_tile.x, next_tile.y, 1) == 0:
				self.player_pos.y = next_pos.y

				

		if next_pos.x >= 0 and next_pos.y >= 0 and colcheck == 0:
			self.player_pos = next_pos
		colcheck = 0

		
		self.coords = str(self.player_pos)
		debug_menu = self.font.render(self.coords, True, (255,255,255), (0,0,0))
		self._screen.blit(debug_menu, (0,0))	

	def camera(self):

		if self.display_pos.x > (3 *self.weight / 4) and not self.cameralock_x:
			self.camera_pos.x += self.speed * self.dt
		if self.display_pos.x < (self.weight / 4) and not self.cameralock_x:
			self.camera_pos.x -= self.speed * self.dt
		if self.display_pos.y > (3 * self.height / 4) and not self.cameralock_y:
			self.camera_pos.y += self.speed * self.dt
		if self.display_pos.y < (self.height / 4) and not self.cameralock_y:
			self.camera_pos.y -= self.speed * self.dt
		self.cameralock_x = False
		self.cameralock_y = False		
		if self.camera_pos.x < 0:
			self.camera_pos.x = 0
			self.cameralock_x = True
		if self.camera_pos.y < 0:
			self.camera_pos.y = 0
			self.cameralock_y = True
		if self.camera_pos.x > (self.mapwidth * 16) - self.weight:
			self.camera_pos.x = self.mapwidth * 16 - self.weight
			self.cameralock_x = True
		if self.camera_pos.y > (self.mapheight * 16) - self.height:
			self.camera_pos.y = (self.mapheight * 16) - self.height
			self.cameralock_y = True
		self.camera_pos = pygame.Vector2(round(self.camera_pos.x), round(self.camera_pos.y))

	def enemies_update(self):
		self.enemy1_pos = pygame.Vector2(200, 200)
		self.enemy1.update(self.enemy1_pos - self.camera_pos)
		self.enemies.draw(self._screen)
		pass

	def ui(self):
		healthbar = pygame,rect(3, 3)
	def upper_limit(self, number, limit):
		if self.number > self.limit:
			self.number = self.limit
	def upper_limit(self, number, limit):
		if self.number < self.limit:
			self.number = self.limit
	def crash_handler(self, e):
		crash_message = str(e)
		apology = "oopsies"
		while crash_message != 0:
			self._screen.fill("blue")
			oops = self.font.render(apology, True, (0,0,255), (255,255,255))
			crash = self.font.render(crash_message, True, (0,0,255), (255,255,255))
			self._screen.blit(oops, (0,0))
			self._screen.blit(crash, (0,24))
			pygame.display.flip()

		
class Player(pygame.sprite.Sprite):
	def __init__(self, pos, image):
		super().__init__()

		self.image = image
		self.level = 0
		self.hp = 100
		self.name = 'Erlong'
		self.facing = pygame.Vector2(0,1)

		self.rect = self.image.get_rect(center = pos)
	def update(self, pos):

		self.image = image
		self.rect = self.image.get_rect(center = pos)
class Enemy(pygame.sprite.Sprite):
	def __init__(self, pos, image):
		super().__init__()
		self.pos = pos
		self.image = image
		self.rect = self.image.get_rect(center = pos)
	def update(self, pos):
		self.image = self.image
		self.rect = self.image.get_rect(center = pos)
class Spell(pygame.sprite.Sprite):
	def __init__(self, pos, image, direction):
		super().__init__()
		self.pos = pos
		self.image = image
		self.direction = pygame.Vector2(1, direction.y)
		self.speed = 1
		self.rect = self.image.get_rect(center = self.pos)
	def update(self):
		self.pos.x += self.direction.x
		self.rect = self.image.get_rect(center = self.pos)

		#check_collision = sprite

class Text():
	def __init__(self, font, string, screen, color, smooth, pos):
		self.text = font.render(string, smooth, color)
		screen.blit(self.text, pos)


if __name__ == "__main__" :


	mainmenu = menu.Menu()
	mainmenu.mainmenu()
	mainmenu.on_quit()


pygame.quit()
