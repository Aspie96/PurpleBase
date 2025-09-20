import math
import os
import random
import sys
from pyglet import gui, media, options
from pyglet.gl import GL_TRIANGLES
from pyglet.graphics import Group, ShaderGroup
from pyglet.graphics.shader import Shader, ShaderProgram
from pyglet.graphics.vertexdomain import VertexList
from pyglet.image import AbstractImage
from pyglet.shapes import Rectangle
from pyglet.sprite import Sprite
from pyglet.text import Label, decode_text
from pyglet.text.layout import ScrollableTextLayout
from pyglet.window import FPSDisplay, key
from game.collisions import CircleCollider, Collider, RectCollider
from game.common import Transform2D, Vec2D
from game.gaming import Form, Game, GameObject, Level
import resources

top_path = os.path.dirname(os.path.abspath(__file__))

class Bead(GameObject):
	def __init__(self, level, pos, size):
		if size == 0:
			images = [
				resources.bead_large01_image,
				resources.bead_large02_image,
			]
		elif size == 1:
			images = [
				resources.bead_medium01_image,
				resources.bead_medium02_image,
			]
		else:
			images = [
				resources.bead_small01_image,
				resources.bead_small02_image,
			]
		image = random.choice(images)

		super().__init__(level, Sprite(image, batch=level.game.main_batch), pos)

		self.collider = None
		self.parallax = 1 / 2 ** size

class Block(GameObject):
	def __init__(self, level, pos):
		image = random.choice([
			resources.block03_01_image,
			resources.block03_02_image,
			resources.block03_03_image,
			resources.block03_04_image,
			resources.block03_05_image
		])

		super().__init__(level, Sprite(image, batch=level.game.main_batch), pos)

		self.collider = RectCollider(Vec2D(-image.width / 2, -image.height / 2), Vec2D(image.width / 2, image.height / 2))

class Cloud01(GameObject):
	def __init__(self, level, pos):
		super().__init__(level, Sprite(resources.cloud01_image, batch=level.game.main_batch), pos)

		self.collider = None
		self.parallax = 0.1

class Cloud02(GameObject):
	def __init__(self, level, pos):
		super().__init__(level, Sprite(resources.cloud02_image, batch=level.game.main_batch), pos)

		self.collider = None
		self.parallax = 0.05

class Cloud03(GameObject):
	def __init__(self, level, pos):
		image = random.choice([
			resources.cloud02_image,
			resources.cloud03_image
		])

		super().__init__(level, Sprite(image, batch=level.game.main_batch), pos)

		self.collider = None
		self.parallax = 0.05

class Coin(GameObject):
	def __init__(self, level, pos):
		super().__init__(level, Sprite(resources.coin03_image, batch=level.game.main_batch), pos)

		assert self.sprite is not None
		assert isinstance(self.sprite.image, AbstractImage)
		self.collider = CircleCollider(Vec2D(0, 0), self.sprite.image.width / 2)

class Door(GameObject):
	rect_collider: RectCollider
	closed: bool

	def __init__(self, level, pos):
		super().__init__(level, Sprite(resources.door01_closed_image, batch=level.game.main_batch), pos)

		width = resources.door01_closed_image.width * 6 / 32
		self.rect_collider = RectCollider(
			Vec2D(-width / 2, -resources.door01_closed_image.height / 2),
			Vec2D(width / 2, resources.door01_open_image.height / 2)
		)
		self.collider = self.rect_collider
		self.closed = True

	def handle_message(self, sender, message):
		if isinstance(sender, Player):
			assert self.sprite is not None
			if message == "open":
				self.sprite.image = resources.door01_open_image
				self.collider = None
				self.closed = False
			elif message == "close":
				self.sprite.image = resources.door01_closed_image
				self.collider = self.rect_collider
				self.closed = True

class HorizontalBarCollider(Collider):
	y: float
	height: float
	_trans_y: float

	def __init__(self, y, height):
		self.y = y
		self.height = height

	def update(self, trans):
		self._trans_y = trans.apply(Vec2D(0, self.y)).y

	def collides_with(self, other):
		self_y = self._trans_y
		if isinstance(other, RectCollider):
			(_, other_y), (_, other_Y) = other._trans_xy, other._trans_XY
			return other_y < self_y + self.height and other_Y > self_y
		if isinstance(other, CircleCollider):
			(_, other_center_y), other_rad = other._trans_center, other._trans_rad
			return other_center_y - other_rad < self_y + self.height and other_center_y + other_rad > self_y
		assert False

	def collision_vector(self, other):
		self_y = self._trans_y
		if isinstance(other, CircleCollider):
			other_center, other_rad = other._trans_center, other._trans_rad
			if self_y < other_center.y < self_y + self.height:
				diff_y = other_center.y - self_y
				diff_Y = self_y + self.height - other_center.y
				if diff_y < diff_Y:
					return Vec2D(0, diff_Y + other_rad), Vec2D(0, 1)
				return Vec2D(0, -diff_Y - other_rad), Vec2D(0, -1)
			if other_center.y < self_y:
				best_y = self_y
			else:
				best_y = min(other_center.y, self_y + self.height)
			diff = other_center.y - best_y
			dist = abs(diff)
			norm = dist - other_rad
			vers = Vec2D(0, diff) / dist
			vec = vers * norm
			return vec, vers
		if isinstance(other, RectCollider):
			(_, other_y), (_, other_Y) = other._trans_xy, other._trans_XY
			if self_y + self.height < other_y:
				vec = Vec2D(0, other_y - self_y - self.height)
				return vec, vec / abs(other_y - self_y - self.height)
			if self_y > other_Y:
				vec = Vec2D(0, other_Y - self_y)
				return vec, vec / abs(other_Y - self_y)
			self_center_y = self_y + self.height / 2
			other_center_y = (other_y + other_Y) / 2
			dist = other_center_y - self_center_y
			if dist < 0:
				y = other_Y - self_y
			else:
				y = other_y - self_y - self.height
			vec = Vec2D(0, y)
			return vec, -vec / abs(y)
		assert False

class HorizontalBar(GameObject):
	def __init__(self, level, y):
		pos = Vec2D(level.game.game_window.width / 2, y)

		super().__init__(level, Sprite(resources.horizontal_bar_image, batch=level.game.main_batch), pos)

		self.collider = HorizontalBarCollider(-8, 16)
		self.parallax = Vec2D(0, 1)

class HotAirBalloon(GameObject):
	__key_handler: key.KeyStateHandler
	random_velocity: Vec2D
	initial_pos: Vec2D
	prev_dir: int

	def __init__(self, level, pos):
		super().__init__(level, Sprite(resources.hot_air_balloon02_animation, batch=level.game.main_batch), pos)

		width = resources.hot_air_balloon02_animation.frames[0].image.width
		height = resources.hot_air_balloon02_animation.frames[0].image.height
		self.collider = RectCollider(Vec2D(-width / 2, -height / 2), Vec2D(width / 2, height / 2))
		self.__key_handler = key.KeyStateHandler()
		self.event_handlers = [self, self.__key_handler]
		p = 100 * 60 / (100 * 60 + 1)
		f = (1 - p ** 2) ** 0.5
		x = random.gauss() / f
		y = random.gauss() / f
		self.random_velocity = Vec2D(x, y)
		self.initial_pos = pos
		self.prev_dir = 0

	def update(self, dt):
		super().update(dt)

		p = 100 / (100 + dt)
		f = (1 - p ** 2) ** 0.5
		x = random.gauss() / f
		y = random.gauss() / f
		new_velocity = Vec2D(x, y)
		self.random_velocity = self.random_velocity * p + new_velocity
		assert self.sprite is not None
		if self.__key_handler[key.DOWN]:
			self.velocity = self.random_velocity * f + Vec2D(0, -100)
			if self.prev_dir != 1:
				self.sprite.image = resources.hot_air_balloon02_down_animation
				self.prev_dir = 1
		elif self.__key_handler[key.UP]:
			self.velocity = self.random_velocity * f + Vec2D(0, 100)
			if self.prev_dir != 2:
				self.sprite.image = resources.hot_air_balloon02_up_image
				self.prev_dir = 2
		else:
			self.velocity = self.random_velocity * f + Vec2D(0, 0)
			if self.prev_dir != 0:
				self.sprite.image = resources.hot_air_balloon02_animation
				self.prev_dir = 0
		self.level.shift = self.initial_pos - self.trans.pos

	def handle_collision_with(self, other, is_new):
		del is_new
		if isinstance(other, HorizontalBar):
			self.trans.pos = self.initial_pos
			assert isinstance(self.level, TransitionLevel)
			self.level.restart()
			self.level.send_message(self, lambda obj: isinstance(obj, Scorer), "reset")
			sound = resources.horizontal_bar_sound.play()
			sound.volume = self.level.game.sound_volume

class InvisibleWall(GameObject):
	def __init__(self, level, pos, width, height):
		super().__init__(level, None, pos)

		self.collider = RectCollider(Vec2D(-width / 2, -height / 2), Vec2D(width / 2, height / 2))

class Ladder(GameObject):
	def __init__(self, level, pos):
		super().__init__(level, Sprite(resources.ladder_image, batch=level.game.main_batch), pos)

		assert self.sprite is not None
		assert isinstance(self.sprite.image, AbstractImage)
		self.collider = RectCollider(
			Vec2D(-self.sprite.image.width / 2, -self.sprite.image.height / 2),
			Vec2D(self.sprite.image.width / 2, self.sprite.image.height / 2)
		)

class LargeAirBalloon(GameObject):
	def __init__(self, level, pos):
		super().__init__(level, Sprite(resources.large_air_balloon_image, batch=level.game.main_batch), pos)

		self.collider = None

class LevelUpgrader(GameObject):
	def __init__(self, level, pos):
		super().__init__(level, Sprite(resources.level_upgrader01_image, batch=level.game.main_batch), pos)

		self.collider = RectCollider(
			Vec2D(-resources.level_upgrader01_image.width / 2, -resources.level_upgrader01_image.height / 2),
			Vec2D(resources.level_upgrader01_image.width / 2, resources.level_upgrader01_image.height / 2)
		)

class Moon(GameObject):
	def __init__(self, level, pos):
		super().__init__(level, Sprite(resources.moon01_image, batch=level.game.main_batch), pos)

		self.collider = None
		self.parallax = 0

class PlayerCollider(Collider):
	c_center: Vec2D
	c_rad: float
	r_xy: Vec2D
	r_XY: Vec2D
	_trans_c_center: Vec2D
	_trans_c_rad: float
	_trans_r_xy: Vec2D
	_trans_r_XY: Vec2D
	_trans_r_Xy: Vec2D
	_trans_r_xY: Vec2D

	def __init__(self, xy, XY):
		(x, y), (X, Y) = xy, XY
		xy = Vec2D(min(x, X), min(y, Y))
		XY = Vec2D(max(x, X), max(y, Y))
		self.c_rad = (XY.x - xy.x) / 2
		self.c_center = Vec2D((xy.x + XY.x) / 2, XY.y - self.c_rad)
		self.r_xy = xy
		self.r_XY = Vec2D(XY.x, self.c_center.y)
		self._trans_c_center = self.c_center
		self._trans_c_rad = self.c_rad
		self._trans_r_xy = self.r_xy
		self._trans_r_XY = self.r_XY
		self._trans_r_Xy = Vec2D(self.r_XY.x, self.r_xy.y)
		self._trans_r_xY = Vec2D(self.r_xy.x, self.r_XY.y)

	def update(self, trans):
		self._trans_r_xy = trans.apply(self.r_xy)
		self._trans_r_XY = trans.apply(self.r_XY)
		Xy = Vec2D(self.r_XY.x, self.r_xy.y)
		self._trans_r_Xy = trans.apply(Xy)
		xY = Vec2D(self.r_xy.x, self.r_XY.y)
		self._trans_r_xY = trans.apply(xY)
		self._trans_c_center = trans.apply(self.c_center)
		self._trans_c_rad = trans.apply_scale(self.c_rad)

	def collides_with(self, other):
		(self_r_x, self_r_y), (self_r_X, self_r_Y) = self._trans_r_xy, self._trans_r_XY
		if isinstance(other, RectCollider):
			(other_x, other_y), (other_X, other_Y) = other._trans_xy, other._trans_XY
			if other_y < self_r_Y:
				return other_x < self_r_X and other_X > self_r_x and other_Y > self_r_y
			(self_c_center_x, self_c_center_y), self_c_rad = self._trans_c_center, self._trans_c_rad
			if other_x < self_c_center_x < other_X and other_y < self_c_center_y < other_Y:
				return True
			if self_c_center_x < other_x:
				best_x = other_x
			else:
				best_x = min(self_c_center_x, other_X)
			return (self_c_center_x - best_x) ** 2 + (self_c_center_y - other_y) ** 2 < self_c_rad ** 2
		if isinstance(other, CircleCollider):
			(other_center_x, other_center_y), other_rad = other._trans_center, other._trans_rad
			if other_center_y < self_r_Y:
				if self_r_x < other_center_x < self_r_X and self_r_y < other_center_y < self_r_Y:
					return True
				if other_center_x < self_r_x:
					best_x = self_r_x
				else:
					best_x = min(other_center_x, self_r_X)
				if other_center_y < self_r_y:
					best_y = self_r_y
				else:
					best_y = min(other_center_y, self_r_Y)
				return (other_center_x - best_x) ** 2 + (other_center_y - best_y) ** 2 < other_rad ** 2
			diff = self._trans_c_center - other._trans_center
			return diff.squared_norm() < (self._trans_c_rad + other._trans_rad) ** 2
		assert False

	def collision_vector(self, other):
		(self_r_x, self_r_y), (self_r_X, self_r_Y) = self._trans_r_xy, self._trans_r_XY
		if isinstance(other, CircleCollider):
			other_center, other_rad = other._trans_center, other._trans_rad
			if other_center.y < self_r_Y:
				if self_r_x < other_center.x < self_r_X and self_r_y < other_center.y < self_r_Y:
					diff_x = other_center.x - self_r_x
					diff_X = self_r_X - other_center.x
					diff_y = other_center.y - self_r_y
					diff_Y = self_r_Y - other_center.y
					if diff_x < min(diff_X, diff_y, diff_Y):
						return Vec2D(diff_x + other_rad, 0), Vec2D(1, 0)
					if diff_X < min(diff_y, diff_Y):
						return Vec2D(-diff_X - other_rad, 0), Vec2D(-1, 0)
					if diff_y < diff_Y:
						return Vec2D(0, diff_Y + other_rad), Vec2D(0, 1)
					return Vec2D(0, -diff_Y - other_rad), Vec2D(0, -1)
				if other_center.x < self_r_x:
					best_x = self_r_x
				else:
					best_x = min(other_center.x, self_r_X)
				if other_center.y < self_r_y:
					best_y = self_r_y
				else:
					best_y = min(other_center.y, self_r_Y)
				best = Vec2D(best_x, best_y)
				diff = other_center - best
				dist = diff.norm()
				norm = dist - other_rad
				vers = diff / dist
				vec = vers * norm
				return vec, vers
			diff = other._trans_center - self._trans_c_center
			dist = diff.norm()
			tot_rad = self._trans_c_rad + other._trans_rad
			norm = dist - tot_rad
			vers = diff / dist
			vec = vers * norm
			return vec, vers
		if isinstance(other, RectCollider):
			(other_x, other_y), (other_X, other_Y) = other._trans_xy, other._trans_XY
			if other_y < self_r_Y:
				if self_r_X < other_x:
					if self_r_y > other_Y:
						vec = other._trans_xY - self._trans_r_Xy
						return vec, vec / vec.norm()
					vec = Vec2D(other_x - self_r_X, 0)
					return vec, vec / abs(other_x - self_r_X)
				if self_r_x > other_X:
					if self_r_y > other_Y:
						vec = other._trans_XY - self._trans_r_xy
						return vec, vec / vec.norm()
					vec = Vec2D(other_X - self_r_x, 0)
					return vec, vec / abs(other_X - self_r_y)
				if self_r_y > other_Y:
					vec = Vec2D(0, other_Y - self_r_y)
					return vec, vec / abs(other_Y - self_r_y)
				self_center = (self._trans_r_xy + self._trans_r_XY) / 2
				other_center = (other._trans_xy + other._trans_XY) / 2
				dist = other_center - self_center
				if dist.x < 0:
					x = other_X - self_r_x
				else:
					x = other_x - self_r_X
				if dist.y < 0:
					y = other_Y - self_r_y
				else:
					y = other_y - self_r_Y
				if abs(x) < abs(y):
					vec = Vec2D(x, 0)
					return vec, -vec / abs(x)
				vec = Vec2D(0, y)
				return vec, -vec / abs(y)
			self_center, self_rad = self._trans_c_center, self._trans_c_rad
			if self_center.x < other_x:
				best_x = other_x
			else:
				best_x = min(self_center.x, other_X)
			best = Vec2D(best_x, other_y)
			diff = self_center - best
			dist = diff.norm()
			norm = dist - self_rad
			vers = -diff / dist
			vec = vers * norm
			return vec, vers
		assert False

class Player(GameObject):
	__key_handler: key.KeyStateHandler
	__ground: bool
	__ladder: bool
	__prev_ladder: bool
	min_x_shift: float
	max_x_shift: float
	g: Vec2D
	jump: Vec2D

	def __init__(self, level, pos, min_x_shift, max_x_shift, g=-400, jump=400):
		super().__init__(level, Sprite(resources.player05_image, batch=level.game.main_batch), pos)

		assert self.sprite is not None
		assert isinstance(self.sprite.image, AbstractImage)
		self.collider = PlayerCollider(
			Vec2D(-self.sprite.image.width / 2, -self.sprite.image.height / 2),
			Vec2D(self.sprite.image.width / 2, self.sprite.image.height / 2)
		)
		self.__key_handler = key.KeyStateHandler()
		self.__ground = False
		self.__ladder = False
		self.event_handlers = [self, self.__key_handler]
		self.min_x_shift = min_x_shift
		self.max_x_shift = max_x_shift
		self.g = Vec2D(0, g)
		self.jump = Vec2D(0, jump)

	def update(self, dt):
		if not self.__ladder:
			self.velocity += dt * self.g / 2

		super().update(dt)

		if not self.__ladder:
			self.velocity += dt * self.g / 2
		assert self.sprite is not None
		if self.__ground or self.__ladder:
			if self.__key_handler[key.LEFT]:
				self.velocity = Vec2D(-100, self.velocity.y)
				self.sprite.image = resources.player05_left_image
			elif self.__key_handler[key.RIGHT]:
				self.velocity = Vec2D(100, self.velocity.y)
				self.sprite.image = resources.player05_right_image
			else:
				self.velocity = Vec2D(0, self.velocity.y)
				self.sprite.image = resources.player05_image
		if self.__ladder:
			if self.__key_handler[key.DOWN]:
				self.velocity = Vec2D(self.velocity.x, -100)
				self.sprite.image = resources.player05_down_image
			elif self.__key_handler[key.UP]:
				self.velocity = Vec2D(self.velocity.x, 100)
				self.sprite.image = resources.player05_up_image
			else:
				self.velocity = Vec2D(self.velocity.x, 0)
		self.__ground = False
		self.__prev_ladder = self.__ladder
		self.__ladder = False
		self.level.shift = Vec2D(max(min(150 - self.trans.pos.x, self.min_x_shift), self.max_x_shift), 0)

	def on_key_press(self, symbol, _):
		if not self.level.game.paused and self.__ground and symbol == key.UP:
			self.velocity += self.jump
			sound = resources.jump_sound.play()
			sound.volume = self.level.game.sound_volume

	def handle_collision_with(self, other, is_new):
		del is_new
		if isinstance(other, (Block, SmallBlock, InvisibleWall, Door)):
			assert self.collider is not None
			vec, vers = self.collider.collision_vector(other.collider)
			self.trans.pos += vec
			self.collider.update(self.trans)
			vers_y = Vec2D(vers.y, -vers.x)
			proj_y = self.velocity.dot(vers_y)
			self.velocity = vers_y * proj_y
			if vers.y < -0.5:
				self.__ground = True
			else:
				self.level.shift = Vec2D(max(min(150 - self.trans.pos.x, self.min_x_shift), self.max_x_shift), 0)
		elif isinstance(other, Coin):
			self.level.game.score_point()
			sound = resources.coin_sound.play()
			sound.volume = self.level.game.sound_volume
			other.dead = True
		elif isinstance(other, RedDot):
			self.level.send_message(self, lambda obj: isinstance(obj, Door), "open")
			other.dead = True
			sound = resources.red_dot_sound.play()
			sound.volume = self.level.game.sound_volume
		elif isinstance(other, Ladder):
			self.__ladder = True
			if not self.__prev_ladder:
				self.velocity = Vec2D(self.velocity.x, 0)
		elif isinstance(other, LevelUpgrader):
			self.level.next_iteration(lambda: self.level.game.next_level())
			sound = resources.level_sound.play()
			sound.volume = self.level.game.sound_volume
			self.level.game.score_point(20)
			other.dead = True

class RedDot(GameObject):
	step: int
	original_pos = Vec2D
	offset: Vec2D
	phase: float
	y_phase: float

	def __init__(self, level, pos):
		super().__init__(level, Sprite(resources.red_dot01_image, batch=level.game.main_batch), pos)

		assert self.sprite is not None
		assert isinstance(self.sprite.image, AbstractImage)
		width = self.sprite.image.width * 6 / 32
		self.collider = CircleCollider(Vec2D(0, 0), width / 2)
		self.step = 0
		self.original_pos = pos
		self.offset = Vec2D(0, 0)
		self.phase = 2 * math.pi
		self.y_phase = 0

	def next_offset(self, increment):
		offset = self.offset
		step = self.step
		phase = self.phase
		if step == 0:
			phase += increment
			x = math.sin(phase)
			y = math.cos(phase)
			x -= math.sqrt(2)
			offset = Vec2D(x, y)
			if phase > 9 * math.pi / 4:
				step = 1
		elif step == 1:
			offset += Vec2D(increment, -increment) / math.sqrt(2)
			if offset.y < -math.cos(math.pi / 4):
				phase = 7 * math.pi / 4
				step = 2
		elif self.step == 2:
			phase += increment
			x = math.sin(phase)
			y = -math.cos(phase)
			x += math.sqrt(2)
			offset = Vec2D(x, y)
			if phase > 13 * math.pi / 4:
				step = 3
		elif step == 3:
			offset += Vec2D(-increment, -increment) / math.sqrt(2)
			if offset.y < -math.cos(math.pi / 4):
				phase = 3 * math.pi / 4
				step = 0
		return offset, step, phase

	def update(self, dt):
		super().update(dt)

		if math.cos(self.y_phase) < 0:
			sign = -1
		else:
			sign = 1
		assert isinstance(self.level, Level2)
		if self.trans.pos.y < self.level.player.trans.pos.y:
			self.y_phase -= sign * dt
		else:
			self.y_phase += sign * dt
		y_add = Vec2D(0, math.sin(self.y_phase) * 100)
		offset1, step1, phase1 = self.next_offset(dt / 2)
		offset2, step2, phase2 = self.next_offset(dt * 2)
		pos1 = self.original_pos + y_add + offset1 * 150
		pos2 = self.original_pos + y_add + offset2 * 150
		dist1 = pos1.dist(self.level.player.trans.pos)
		dist2 = pos2.dist(self.level.player.trans.pos)
		if dist1 < dist2:
			self.offset = offset2
			self.step = step2
			self.phase = phase2
		else:
			self.offset = offset1
			self.step = step1
			self.phase = phase1
		self.trans.pos = self.original_pos + y_add + self.offset * 150

class Scorer(GameObject):
	initial_score: int
	start_time: float
	frequency: float
	slider_sprite: Sprite
	value: float
	progress: float

	def __init__(self, level, pos, frequency=0.25):
		super().__init__(level, Sprite(resources.scorer_base_image, batch=level.game.main_batch), pos)

		self.collider = None
		self.parallax = 0
		self.initial_score = self.level.game.score
		self.start_time = self.level.time
		self.frequency = frequency
		self.slider_sprite = Sprite(resources.scorer_slider_image, batch=level.game.main_batch)
		self.value = 0
		self.progress = 0.5

	def update(self, dt):
		super().update(dt)

		time = self.level.time - self.start_time
		self.value = math.sin(time * self.frequency * 2 * math.pi)
		self.progress += dt * self.frequency * 2
		if self.progress > 1:
			self.level.game.score_point()
			if self.level.game.score - self.initial_score >= 200:
				self.level.next_iteration(lambda: self.level.game.next_level())
				sound = resources.level_sound.play()
				sound.volume = self.level.game.sound_volume
				self.level.game.score_point(20)
			else:
				self.progress -= 1

	def update_sprite(self):
		super().update_sprite()

		assert self.sprite is not None
		assert isinstance(self.sprite.image, AbstractImage)
		assert isinstance(self.slider_sprite.image, AbstractImage)
		y = (self.value * (self.sprite.image.height - self.sprite.image.width * 2 - self.slider_sprite.image.height)) / 2
		sprite_pos = Vec2D(self.trans.pos.x, self.trans.pos.y + y)
		if self.pixel_pos:
			self.slider_sprite.x, self.slider_sprite.y = sprite_pos.round()
		else:
			self.slider_sprite.x, self.slider_sprite.y = sprite_pos

	def handle_message(self, sender, message):
		if isinstance(sender, HotAirBalloon):
			if message == "reset":
				self.start_time = self.level.time
				self.progress = 0.5
				self.level.game.set_score(self.initial_score)

	def delete(self):
		super().delete()

		self.slider_sprite.delete()

class SmallBlock(GameObject):
	def __init__(self, level, pos):
		image = random.choice([
			resources.block_small01_01_image,
			resources.block_small01_02_image,
			resources.block_small01_03_image,
			resources.block_small01_04_image,
			resources.block_small01_05_image
		])

		super().__init__(level, Sprite(image, batch=level.game.main_batch), pos)

		self.collider = RectCollider(Vec2D(-image.width / 2, -image.height / 2), Vec2D(image.width / 2, image.height / 2))

class SettingsForm(Form):
	game: "PurpleBase"

	def __init__(self, game):
		super().__init__(
			game,
			"Options",
			game.game_window.width - 100,
			320,
			resources.close_button_image,
			font_name=resources.main_font,
			order=4
		)

		margin_bottom = (game.game_window.height - 320) / 2
		fps_toggle_label = Label(
			text="Show framerate",
			x=game.game_window.width / 2 - 16,
			y=margin_bottom + 176,
			anchor_x="right",
			font_name=resources.main_font,
			batch=game.main_batch,
			group=self.group
		)
		self.elements.append(fps_toggle_label)
		fps_toggle = gui.ToggleButton(
			game.game_window.width / 2 + 16,
			margin_bottom + 168,
			resources.toggle_on_image,
			resources.toggle_off_image,
			batch=game.main_batch,
			group=self.group
		)
		fps_toggle.set_handler("on_toggle", self.on_fps_toggle_toggle)
		fps_toggle.value = game.show_counter
		self.add_widget(fps_toggle)
		self.add_slider("Music volume", margin_bottom + 112, game.music_volume * 50, self.on_music_volume_slider_change)
		self.add_slider("Sound volume", margin_bottom + 48, game.sound_volume * 50, self.on_sound_volume_slider_change)

	def add_slider(self, text, y, value, on_change):
		slider_label = Label(
			text=text,
			x=self.game.game_window.width / 2 - 16,
			y=y,
			anchor_x="right",
			font_name=resources.main_font,
			batch=self.game.main_batch,
			group=self.group
		)
		self.elements.append(slider_label)
		slider = gui.Slider(
			self.game.game_window.width // 2 + 16,
			y - 4,
			resources.slider_base_image,
			resources.slider_knob_image,
			batch=game.main_batch,
			group=self.group
		)
		slider.value = value
		slider.set_handler("on_change", on_change)
		self.add_widget(slider)

	def on_fps_toggle_toggle(self, _, value):
		self.game.show_counter = value

	def on_music_volume_slider_change(self, _, value):
		self.game.set_music_volume(value / 50)

	def on_sound_volume_slider_change(self, _, value):
		self.game.set_sound_volume(value / 50)

class InfoForm(Form):
	game: "PurpleBase"
	text_layout: ScrollableTextLayout
	scrolling: bool
	scrolling_pos: float
	press_time: float
	scroll_direction: int

	def __init__(self, game):
		super().__init__(
			game,
			"Info",
			game.game_window.width - 100,
			320,
			resources.close_button_image,
			font_name=resources.main_font,
			order=4
		)

		with open(os.path.join(top_path, "credits.txt")) as fp:
			text = fp.read()
		document = decode_text(text)
		self.text_layout = ScrollableTextLayout(
			document,
			x=100,
			y=game.game_window.height - 425,
			width=game.game_window.width - 200,
			height=225,
			multiline=True,
			batch=game.main_batch,
			group=self.group
		)
		self.text_layout.document.set_style(0, -1, {
			"color": (255, 255, 255, 255),
			"font_name": resources.main_font
		})
		self.text_layout.view_y = -100
		game.game_window.push_handlers(self)
		self.elements.append(self.text_layout)
		self.scrolling = False
		self.scrolling_pos = 0
		self.press_time = 0
		self.scroll_direction = 0
		assert self.text_layout.width is not None
		scrollbar_x = self.text_layout.x + self.text_layout.width
		down_button = gui.PushButton(
			int(scrollbar_x),
			int(self.text_layout.y),
			resources.scrollbar_down_button_image,
			resources.scrollbar_down_button_image,
			batch=game.main_batch,
			group=self.group
		)
		down_button.set_handler("on_press", self.on_down_button_press)
		down_button.set_handler("on_release", self.on_down_button_release)
		self.add_widget(down_button)
		assert self.text_layout.height is not None
		up_button = gui.PushButton(
			int(scrollbar_x),
			int(self.text_layout.y) + self.text_layout.height - 16,
			resources.scrollbar_up_button_image,
			resources.scrollbar_up_button_image,
			batch=game.main_batch,
			group=self.group
		)
		up_button.set_handler("on_press", self.on_up_button_press)
		up_button.set_handler("on_release", self.on_up_button_release)
		self.add_widget(up_button)
		scrollbar_background = Rectangle(
			scrollbar_x,
			self.text_layout.y + 16,
			16,
			self.text_layout.height - 32,
			color=(255, 191, 255),
			batch=game.main_batch,
			group=self.group
		)
		slider_height = (self.text_layout.height - 32) * self.text_layout.height / self.text_layout.content_height
		self.elements.append(scrollbar_background)
		self.slider = Rectangle(
			scrollbar_x,
			self.text_layout.y + self.text_layout.height + slider_height * (self.text_layout.view_y / self.text_layout.height - 1) - 16,
			16,
			slider_height,
			color=(128, 128, 128),
			batch=game.main_batch,
			group=self.group
		)
		self.elements.append(self.slider)

	def update(self, dt):
		if self.scroll_direction != 0:
			assert self.game.level is not None
			self.press_time += dt
			if self.press_time > 0.5:
				view_y = self.text_layout.view_y - self.scroll_direction * dt * 64
				self.scroll_to(view_y)

	def delete(self):
		super().delete()

		self.game.game_window.remove_handlers(self)

	def scroll_to(self, view_y):
		self.text_layout.view_y = view_y
		assert self.text_layout.height is not None
		y2 = self.text_layout.y + self.text_layout.height
		self.slider.y = y2 + self.slider.height * (self.text_layout.view_y / self.text_layout.height - 1) - 16

	def on_mouse_scroll(self, x, y, scroll_x, scroll_y):
		del scroll_x
		x_pos = x / self.game.game_window.scale
		y_pos = y / self.game.game_window.scale
		x1 = self.text_layout.x
		assert self.text_layout.width is not None
		x2 = x1 + self.text_layout.width + 16
		y1 = self.text_layout.y
		assert self.text_layout.height is not None
		y2 = y1 + self.text_layout.height
		if x1 <= x_pos <= x2 and y1 <= y_pos <= y2:
			view_y = self.text_layout.view_y + scroll_y * 4
			self.scroll_to(view_y)

	def on_mouse_press(self, x, y, button, modifiers):
		del button, modifiers
		assert self.text_layout.width is not None
		x1 = self.text_layout.x + self.text_layout.width
		x2 = x1 + 16
		y1 = self.text_layout.y + 16
		assert self.text_layout.height is not None
		y2 = self.text_layout.y + self.text_layout.height - 16
		if x1 <= x <= x2 and y1 <= y <= y2:
			self.scrolling = True
			if y < self.slider.y or y > self.slider.y + self.slider.height:
				self.scrolling_pos = self.slider.height / 2
				m = ((y - y1 + self.slider.height / 2) / (y2 - y1) - 1)
				if m > 0:
					m = 0
					self.scrolling_pos = y + self.slider.height - y2
				else:
					min_m = self.text_layout.height / self.text_layout.content_height - 1
					if m < min_m:
						m = min_m
						self.scrolling_pos = y - (m + 1) * (y2 - y1) - y1 + self.slider.height
				view_y = m * self.text_layout.content_height
				self.scroll_to(view_y)
			else:
				self.scrolling_pos = y - self.slider.y

	def on_mouse_release(self, x, y, button, modifiers):
		del x, y, button, modifiers
		self.scrolling = False

	def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
		del x, buttons, modifiers, dx, dy
		if self.scrolling:
			y1 = self.text_layout.y + 16
			assert self.text_layout.height is not None
			y2 = self.text_layout.y + self.text_layout.height - 16
			view_y = ((y - y1 + self.slider.height - self.scrolling_pos) / (y2 - y1) - 1) * self.text_layout.content_height
			self.scroll_to(view_y)

	def on_key_press(self, symbol, modifiers):
		del modifiers
		assert self.game.level is not None
		assert self.text_layout.height is not None
		if symbol == key.DOWN:
			self.press_time = 0
			self.scroll_direction = 1
			view_y = self.text_layout.view_y - 8
			self.scroll_to(view_y)
		elif symbol == key.UP:
			self.press_time = 0
			self.scroll_direction = -1
			view_y = self.text_layout.view_y + 8
			self.scroll_to(view_y)
		elif symbol == key.PAGEDOWN:
			self.press_time = 0
			self.scroll_direction = 2
			view_y = self.text_layout.view_y - self.text_layout.height / 2
			self.scroll_to(view_y)
		elif symbol == key.PAGEUP:
			self.press_time = 0
			self.scroll_direction = -2
			view_y = self.text_layout.view_y + self.text_layout.height / 2
			self.scroll_to(view_y)
		elif symbol == key.END:
			view_y = self.text_layout.height - self.text_layout.height
			self.scroll_to(view_y)
		elif symbol == key.HOME:
			self.scroll_to(0)

	def on_key_release(self, symbol, modifiers):
		del modifiers
		if symbol in [key.DOWN, key.UP, key.PAGEDOWN, key.PAGEUP]:
			self.scroll_direction = 0

	def on_down_button_press(self, _):
		assert self.game.level is not None
		self.press_time = 0
		self.scroll_direction = 1
		view_y = self.text_layout.view_y - 8
		self.scroll_to(view_y)

	def on_up_button_press(self, _):
		assert self.game.level is not None
		self.press_time = 0
		self.scroll_direction = -1
		view_y = self.text_layout.view_y + 8
		self.scroll_to(view_y)

	def on_down_button_release(self, _):
		self.scroll_direction = 0

	def on_up_button_release(self, _):
		self.scroll_direction = 0

class IntroLevel(Level["PurpleBase"]):
	rectangle: Rectangle
	state: int

	def __init__(self, game):
		super().__init__(game)

		background = Rectangle(
			0,
			0,
			game.game_window.width,
			game.game_window.height,
			color=(64, 0, 64),
			batch=game.main_batch
		)
		self.elements.append(background)
		title_label = Label(
			text="Purple Base",
			x=game.game_window.width / 2,
			y=game.game_window.height - 128,
			anchor_x="center",
			font_name=resources.main_font,
			font_size=40,
			batch=game.main_batch
		)
		self.elements.append(title_label)
		label = Label(
			text="by Valentino Giudice",
			x=game.game_window.width / 2,
			y=game.game_window.height - 288,
			anchor_x="center",
			font_name=resources.main_font,
			batch=game.main_batch
		)
		self.elements.append(label)
		label = Label(
			text="With music by Purrple Cat",
			x=game.game_window.width / 2,
			y=game.game_window.height - 352,
			anchor_x="center",
			font_name=resources.main_font,
			batch=game.main_batch
		)
		self.elements.append(label)
		self.state = 0

	def update(self, dt):
		super().update(dt)

		if self.state == 0:
			if self.time > 3:
				self.state = 1
		elif self.state == 1:
			group = Group(order=2)
			self.rectangle = Rectangle(
				0,
				0,
				self.game.game_window.width,
				self.game.game_window.height,
				color=(0, 0, 0, 0),
				batch=self.game.main_batch,
				group=group
			)
			self.elements.append(self.rectangle)
			self.state = 2
		elif self.state == 2:
			if self.time > 6:
				self.state = 3
			else:
				self.rectangle.color = (0, 0, 0, int(255 * (self.time - 3) / 3))
		elif self.state == 3:
			self.game.next_level()

class TransitionLevel(Level["PurpleBase"]):
	start: float
	transition_duration: float
	group: Group
	transition: Rectangle | None

	def __init__(self, game, transition_duration):
		super().__init__(game)

		self.start = 0
		self.transition_duration = transition_duration
		self.group = Group(order=3)
		self.transition = Rectangle(
			0,
			0,
			game.game_window.width,
			game.game_window.height,
			color=(0, 0, 0, 255),
			batch=game.main_batch,
			group=self.group
		)
		self.elements.append(self.transition)

	def update(self, dt):
		super().update(dt)

		time = (self.time - self.start)
		if self.transition is not None:
			if time > self.transition_duration:
				self.transition.delete()
				self.elements.remove(self.transition)
				self.transition = None
			else:
				self.transition.color = (0, 0, 0, int((1 - time / self.transition_duration) * 255))

	def restart(self):
		self.start = self.time
		if self.transition is None:
			self.transition = Rectangle(
				0,
				0,
				self.game.game_window.width,
				self.game.game_window.height,
				color=(0, 0, 0, 255),
				batch=self.game.main_batch,
				group=self.group
			)
			self.elements.append(self.transition)

	def delete(self):
		super().delete()

		self.transition = None

star_vertex_source = """#version 150 core
#define M_PI 3.1415926535897932384626433832795
in vec2 position;
in vec2 translation;
in float zposition;
out vec4 vertex_colors;

uniform WindowBlock {
	mat4 projection;
	mat4 view;
} window;
uniform float time;
uniform float frequency;

void main() {
	gl_Position = window.projection * window.view * vec4(position + translation, zposition, 1.0);

	vec4 color1 = vec4(1, 1, 0.75, 1);
	vec4 color2 = vec4(0.8, 0.8, 0.75, 1);
	float factor = (1 + sin(time * 2 * M_PI * frequency)) / 2;
	vertex_colors = (1 - factor) * color1 + factor * color2;
}"""

simple_fragment_source = """#version 150 core
in vec4 vertex_colors;
out vec4 final_color;

void main() {
	final_color = vertex_colors;
}"""

class Level1(TransitionLevel):
	player: Player
	trans: Transform2D
	score_label: Label
	music: media.Player
	stars: list[Rectangle]

	def __init__(self, game):
		super().__init__(game, 2)

		vert_shader = Shader(star_vertex_source, "vertex")
		frag_shader = Shader(simple_fragment_source, "fragment")
		background_group = Group(order=-1)
		self.stars = []
		for _ in range(10):
			x = random.randrange(game.game_window.width)
			y = game.game_window.height * (1 - (random.random() ** 2) / 2)
			program = ShaderProgram(vert_shader, frag_shader)
			program["frequency"] = random.uniform(1, 4)
			star = Rectangle(x, y, 2, 2, color=(255, 255, 220), batch=game.main_batch, group=background_group, program=program)
			self.stars.append(star)
			self.elements.append(star)
		cloud = Cloud02(self, Vec2D(550, 500))
		self.game_objects.append(cloud)
		cloud = Cloud01(self, Vec2D(500, 500))
		self.game_objects.append(cloud)
		wall = InvisibleWall(self, Vec2D(-8, 512), 16, 1024)
		self.game_objects.append(wall)
		for i in range(45):
			block = Block(self, Vec2D(64 + i * 128, 32))
			self.game_objects.append(block)
		for i in range(5):
			x = 200 + i * 1080
			for j in range(10):
				block = SmallBlock(self, Vec2D(x + 120 + j * 64, 416))
				self.game_objects.append(block)
			for j in range(10):
				coin = Coin(self, Vec2D(x + 120 + j * 64, 496))
				self.game_objects.append(coin)
			for j in range(7):
				ladder = Ladder(self, Vec2D(x, 128 + j * 64))
				self.game_objects.append(ladder)
			block = SmallBlock(self, Vec2D(x, 576))
			self.game_objects.append(block)
		for i in range(80):
			coin = Coin(self, Vec2D(128 + i * 64, 144))
			self.game_objects.append(coin)
		upgrader = LevelUpgrader(self, Vec2D(5344, 192))
		self.game_objects.append(upgrader)
		wall = InvisibleWall(self, Vec2D(5768, 512), 16, 1024)
		self.game_objects.append(wall)
		max_x_shift = game.game_window.width - 5760
		self.player = Player(self, Vec2D(400, 300), 0, max_x_shift)
		self.game_objects.append(self.player)
		self.trans = Transform2D(Vec2D(10, 0))
		level_label = Label(
			text="Level 1",
			x=game.game_window.width / 2,
			y=game.game_window.height - 32,
			anchor_x="center",
			anchor_y="center",
			font_name=resources.main_font,
			batch=game.main_batch
		)
		self.elements.append(level_label)
		self.score_label = Label(
			x=game.game_window.width - 56,
			y=game.game_window.height - 32,
			anchor_y="center",
			font_name=resources.main_font,
			batch=game.main_batch
		)
		self.elements.append(self.score_label)
		score_sprite = Sprite(
			resources.coin_small01_image,
			x=game.game_window.width - 76,
			y=game.game_window.height - 30,
			batch=game.main_batch
		)
		self.elements.append(score_sprite)
		self.music = resources.music01.play()
		self.music.loop = True

	def update(self, dt):
		super().update(dt)

		self.score_label.text = str(self.game.score)
		for s in self.stars:
			s.program["time"] = self.time

	def check_collisions(self):
		new_collision_pairs = set()
		for obj2 in self.game_objects:
			if not obj2 is self.player and not obj2.dead and self.player.collides_with(obj2):
				is_new = (self.player, obj2) not in self.collision_pairs
				self.player.handle_collision_with(obj2, is_new)
				obj2.handle_collision_with(self.player, is_new)
				new_collision_pairs.add((self.player, obj2))
		self.collision_pairs = new_collision_pairs

	def set_music_volume(self, volume):
		self.music.volume = volume

	def delete(self):
		super().delete()

		self.music.delete()


class Level2(TransitionLevel):
	player: Player
	trans: Transform2D
	score_label: Label
	music: media.Player
	stars: list[Rectangle]

	def __init__(self, game):
		super().__init__(game, 2)

		vert_shader = Shader(star_vertex_source, "vertex")
		frag_shader = Shader(simple_fragment_source, "fragment")
		background_group = Group(order=-1)
		self.stars = []
		for _ in range(10):
			x = random.randrange(game.game_window.width)
			y = game.game_window.height * (1 - (random.random() ** 2) / 2)
			program = ShaderProgram(vert_shader, frag_shader)
			program["frequency"] = random.uniform(1, 4)
			star = Rectangle(x, y, 2, 2, color=(255, 255, 220), batch=game.main_batch, group=background_group, program=program)
			self.stars.append(star)
			self.elements.append(star)
		moon = Moon(self, Vec2D(500, 500))
		self.game_objects.append(moon)
		cloud = Cloud01(self, Vec2D(500, 500))
		self.game_objects.append(cloud)
		wall = InvisibleWall(self, Vec2D(-8, 512), 16, 1024)
		self.game_objects.append(wall)
		for i in range(30):
			block = Block(self, Vec2D(64 + i * 128, 32))
			self.game_objects.append(block)
		for i in range(2):
			x = 200 + i * 1080
			for j in range(10):
				block = SmallBlock(self, Vec2D(x + 120 + j * 64, 416))
				self.game_objects.append(block)
			for j in range(10):
				coin = Coin(self, Vec2D(x + 120 + j * 64, 496))
				self.game_objects.append(coin)
			for j in range(7):
				ladder = Ladder(self, Vec2D(x, 128 + j * 64))
				self.game_objects.append(ladder)
			block = SmallBlock(self, Vec2D(x, 576))
			self.game_objects.append(block)
		for i in range(35):
			coin = Coin(self, Vec2D(64 + i * 64, 144))
			self.game_objects.append(coin)
		for i in range(10):
			coin = Coin(self, Vec2D(2424 + i * 64, 144))
			self.game_objects.append(coin)
		door = Door(self, Vec2D(2360, 160))
		self.game_objects.append(door)
		block = SmallBlock(self, Vec2D(2360, 256))
		self.game_objects.append(block)
		for i in range(10):
			block = SmallBlock(self, Vec2D(2424 + i * 64, 256))
			self.game_objects.append(block)
			coin = Coin(self, Vec2D(2424 + i * 64, 336))
			self.game_objects.append(coin)
		for i in range(5):
			block = SmallBlock(self, Vec2D(3064, 256 + i * 64))
			self.game_objects.append(block)
		door = Door(self, Vec2D(2360, 352))
		self.game_objects.append(door)
		block = SmallBlock(self, Vec2D(2360, 448))
		self.game_objects.append(block)
		upgrader = LevelUpgrader(self, Vec2D(3256, 192))
		self.game_objects.append(upgrader)
		red_dot = RedDot(self, Vec2D(2232, 400))
		self.game_objects.append(red_dot)
		large_air_balloon = LargeAirBalloon(self, Vec2D(3640, resources.large_air_balloon_image.height / 2 + 96))
		self.game_objects.append(large_air_balloon)
		max_x_view = game.game_window.width - 3840
		self.player = Player(self, Vec2D(400, 300), 0, max_x_view)
		self.game_objects.append(self.player)
		self.trans = Transform2D(Vec2D(10, 0))
		self.score_label = Label(
			x=game.game_window.width - 56,
			y=game.game_window.height - 32,
			anchor_y="center",
			font_name=resources.main_font,
			batch=game.main_batch
		)
		self.elements.append(self.score_label)
		score_sprite = Sprite(
			resources.coin_small01_image,
			x=game.game_window.width - 80,
			y=game.game_window.height - 32,
			batch=game.main_batch
		)
		self.elements.append(score_sprite)
		self.music = resources.music02.play()
		self.music.volume = game.music_volume
		self.music.loop = True

	def update(self, dt):
		super().update(dt)

		self.score_label.text = str(self.game.score)
		for s in self.stars:
			s.program["time"] = self.time

	def check_collisions(self):
		new_collision_pairs = set()
		for obj2 in self.game_objects:
			if not obj2 is self.player and not obj2.dead and self.player.collides_with(obj2):
				is_new = (self.player, obj2) not in self.collision_pairs
				self.player.handle_collision_with(obj2, is_new)
				obj2.handle_collision_with(self.player, is_new)
				new_collision_pairs.add((self.player, obj2))
		self.collision_pairs = new_collision_pairs

	def set_music_volume(self, volume):
		self.music.volume = volume

	def delete(self):
		super().delete()

		self.music.delete()

class Level3(TransitionLevel):
	player: HotAirBalloon
	trans: Transform2D
	score_label: Label
	music: media.Player
	stars: list[Rectangle]

	def __init__(self, game):
		super().__init__(game, 2)

		vert_shader = Shader(star_vertex_source, "vertex")
		frag_shader = Shader(simple_fragment_source, "fragment")
		background_group = Group(order=-1)
		self.stars = []
		for _ in range(15):
			x = random.randrange(game.game_window.width)
			y = random.randrange(game.game_window.height)
			program = ShaderProgram(vert_shader, frag_shader)
			program["frequency"] = random.uniform(1, 4)
			star = Rectangle(x, y, 2, 2, color=(255, 255, 220), batch=game.main_batch, group=background_group, program=program)
			self.stars.append(star)
			self.elements.append(star)
		moon = Moon(self, Vec2D(600, 500))
		self.game_objects.append(moon)
		for _ in range(32):
			x = random.randrange(game.game_window.width * 4) - game.game_window.width * 2
			y = random.randrange(game.game_window.height * 2) - game.game_window.height * 1
			cloud = Cloud03(self, Vec2D(x, y))
			self.game_objects.append(cloud)
		for _ in range(64):
			x = random.randrange(game.game_window.width * 4) - game.game_window.width * 2
			y = random.randrange(game.game_window.height * 2) - game.game_window.height * 1
			bead = Bead(self, Vec2D(x, y), 2)
			self.game_objects.append(bead)
		for _ in range(64):
			x = random.randrange(game.game_window.width * 8) - game.game_window.width * 4
			y = random.randrange(game.game_window.height * 4) - game.game_window.height * 2
			bead = Bead(self, Vec2D(x, y), 1)
			self.game_objects.append(bead)
		for _ in range(64):
			x = random.randrange(game.game_window.width * 16) - game.game_window.width * 8
			y = random.randrange(game.game_window.height * 8) - game.game_window.height * 4
			bead = Bead(self, Vec2D(x, y), 0)
			self.game_objects.append(bead)
		horizontal_bar = HorizontalBar(self, -2400)
		self.game_objects.append(horizontal_bar)
		horizontal_bar = HorizontalBar(self, 2400)
		self.game_objects.append(horizontal_bar)
		self.player = HotAirBalloon(self, Vec2D(350, game.game_window.height / 2))
		self.game_objects.append(self.player)
		scorer = Scorer(self, Vec2D(700, game.game_window.height / 2))
		self.game_objects.append(scorer)
		self.trans = Transform2D(Vec2D(10, 0))
		level_label = Label(
			text="Level 3",
			x=game.game_window.width / 2,
			y=game.game_window.height - 32,
			anchor_x="center",
			anchor_y="center",
			font_name=resources.main_font,
			batch=game.main_batch
		)
		self.elements.append(level_label)
		self.score_label = Label(
			x=game.game_window.width - 56,
			y=game.game_window.height - 32,
			anchor_y="center",
			font_name=resources.main_font,
			batch=game.main_batch
		)
		self.elements.append(self.score_label)
		score_sprite = Sprite(
			resources.coin_small01_image,
			x=game.game_window.width - 76,
			y=game.game_window.height - 30,
			batch=game.main_batch
		)
		self.elements.append(score_sprite)
		self.music = resources.music03.play()
		self.music.volume = game.music_volume
		self.music.loop = True

	def update(self, dt):
		super().update(dt)

		self.score_label.text = str(self.game.score)
		for s in self.stars:
			s.program["time"] = self.time

	def check_collisions(self):
		new_collision_pairs = set()
		for obj2 in self.game_objects:
			if isinstance(obj2, HorizontalBar) and not obj2.dead and self.player.collides_with(obj2):
				is_new = (self.player, obj2) not in self.collision_pairs
				self.player.handle_collision_with(obj2, is_new)
				obj2.handle_collision_with(self.player, is_new)
				new_collision_pairs.add((self.player, obj2))
		self.collision_pairs = new_collision_pairs

	def set_music_volume(self, volume):
		self.music.volume = volume

	def delete(self):
		super().delete()

		self.music.delete()

class FinalLevel(TransitionLevel):
	music: media.Player
	rectangle: Rectangle

	def __init__(self, game):
		super().__init__(game, 2)

		background = Rectangle(
			0,
			0,
			game.game_window.width,
			game.game_window.height,
			color=(64, 0, 64),
			batch=game.main_batch
		)
		self.elements.append(background)
		title_label = Label(
			text="Purple Base",
			x=game.game_window.width / 2,
			y=game.game_window.height - 128,
			anchor_x="center",
			font_name=resources.main_font,
			font_size=40,
			batch=self.game.main_batch
		)
		self.elements.append(title_label)
		label = Label(
			text="Game over",
			x=game.game_window.width / 2,
			y=game.game_window.height - 238,
			anchor_x="center",
			font_name=resources.main_font,
			batch=game.main_batch
		)
		self.elements.append(label)
		coin = Coin(self, Vec2D(game.game_window.width / 2 - 16, game.game_window.height - 327))
		self.game_objects.append(coin)
		label = Label(
			text=str(game.score),
			x=game.game_window.width / 2 + 16,
			y=game.game_window.height - 327,
			anchor_y="center",
			font_name=resources.main_font,
			font_size=20,
			batch=game.main_batch
		)
		self.elements.append(label)
		self.music = resources.music04.play()
		self.music.volume = game.music_volume
		self.music.loop = True

	def delete(self):
		super().delete()

		self.music.delete()

class PurpleBase(Game):
	counter: FPSDisplay
	show_counter: bool
	score: int
	vlist: VertexList
	menu_button: gui.PushButton
	info_button: gui.PushButton
	form: Form | None

	def __init__(self):
		options.dpi_scaling = "stretch"

		super().__init__("Purple Base")

		self.game_window.set_icon(resources.icon_image.get_image_data())
		self.levels.append(IntroLevel)
		self.levels.append(Level1)
		self.levels.append(Level2)
		self.levels.append(Level3)
		self.levels.append(FinalLevel)
		self.counter = FPSDisplay(self.game_window)
		self.show_counter = True
		self.score = 0
		vertex_source = """#version 150 core
			in vec2 position;
			in vec4 colors;
			out vec4 vertex_colors;

			uniform WindowBlock {
				mat4 projection;
				mat4 view;
			} window;

			void main() {
				gl_Position = window.projection * window.view * vec4(position, 0.0, 1.0);
				if(gl_Position[1] < 0) {
					vertex_colors = vec4(0.5, 0.25, 0.5, 1);
				} else {
					vertex_colors = vec4(0.25, 0, 0.25, 1);
				}
			}
		"""
		vert_shader = Shader(vertex_source, "vertex")
		frag_shader = Shader(simple_fragment_source, "fragment")
		program = ShaderProgram(vert_shader, frag_shader)
		background_group = ShaderGroup(program, order=-1)
		position = (0, 0, 800, 0, 0, 600, 800, 0, 0, 600, 800, 600)
		colors = (64, 64, 255, 255, 64, 64, 255, 255, 128, 128, 255, 255, 64, 64, 255, 255, 128, 128, 255, 255, 128, 128, 255, 255)
		self.vlist = program.vertex_list(
			6,
			GL_TRIANGLES,
			batch=self.main_batch,
			group=background_group,
			position=("f", position),
			colors=("Bn", colors)
		)
		foregroun_group = Group(order=4)
		self.menu_button = gui.PushButton(
			self.game_window.width - 58,
			48,
			resources.menu_button_image,
			resources.menu_button_image,
			batch=self.main_batch,
			group=foregroun_group
		)
		self.menu_button.set_handler("on_press", self.on_menu_button_press)
		self.game_window.push_handlers(self.menu_button)
		self.info_button = gui.PushButton(
			self.game_window.width - 58,
			94,
			resources.info_button_image,
			resources.info_button_image,
			batch=self.main_batch,
			group=foregroun_group
		)
		self.info_button.set_handler("on_press", self.on_info_button_press)
		self.game_window.push_handlers(self.info_button)
		self.form = None

	def update(self, dt):
		super().update(dt)

		if self.form is not None:
			self.form.update(min(dt, self.dt * 5))

	def score_point(self, points=1):
		self.score += points

	def set_score(self, points):
		self.score = points

	def on_draw(self):
		super().on_draw()

		if self.show_counter:
			self.counter.draw()

	def on_menu_button_press(self, _):
		if self.form is None:
			self.pause()
			self.form = SettingsForm(self)
			self.form.set_handler("on_close", self.on_form_close)
			sound = resources.form_open_sound.play()
			sound.volume = self.sound_volume

	def on_info_button_press(self, _):
		if self.form is None:
			self.pause()
			self.form = InfoForm(self)
			self.form.set_handler("on_close", self.on_form_close)
			sound = resources.form_open_sound.play()
			sound.volume = self.sound_volume

	def on_form_close(self, _):
		self.form = None
		self.unpause()
		sound = resources.form_closed_sound.play()
		sound.volume = self.sound_volume

if getattr(sys, "frozen", False):
	import pyi_splash # type: ignore
	pyi_splash.close()

game = PurpleBase()

game.run()
