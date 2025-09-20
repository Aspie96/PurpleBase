from typing import Callable, Generic, Self, TypeVar
from pyglet import app
from pyglet.clock import schedule_interval
from pyglet.event import EventDispatcher
from pyglet.graphics import Batch, Group
from pyglet.gui import Frame, PushButton, Slider, WidgetBase
from pyglet.shapes import Rectangle
from pyglet.sprite import Sprite
from pyglet.text import Label
from pyglet.window import Window
from .collisions import Collider
from .common import Transform2D, Vec2D

class GameObject:
	level: "Level"
	sprite: Sprite | None
	collider: Collider | None
	trans: Transform2D
	velocity: Vec2D
	parallax: float | Vec2D
	dead: bool
	pixel_pos: bool
	event_handlers: list

	def __init__(self, level, sprite, pos, pixel_pos=False):
		self.level = level
		self.sprite = sprite
		scale = 1
		self.trans = Transform2D(pos, scale=scale)
		self.velocity = Vec2D(0, 0)
		self.parallax = 1
		self.dead = False
		self.pixel_pos = pixel_pos
		self.event_handlers = []

	def update(self, dt):
		self.trans.pos += self.velocity * dt

		if self.collider is not None:
			self.collider.update(self.trans)

	def update_sprite(self):
		if self.sprite is not None:
			sprite_pos = self.trans.pos
			if self.level.shift is not None:
				sprite_pos += self.level.shift * self.parallax
			if self.pixel_pos:
				self.sprite.x, self.sprite.y = sprite_pos.round()
			else:
				self.sprite.x, self.sprite.y = sprite_pos

	def collides_with(self, other):
		if self.collider is None:
			return False
		if other.collider is None:
			return False
		return self.collider.collides_with(other.collider)

	def spawn(self, obj):
		self.level.spawn(obj)

	def delete(self):
		if self.sprite is not None:
			self.sprite.delete()

	def handle_collision_with(self, other, is_new):
		del other, is_new

	def handle_message(self, sender, message):
		del sender, message

G = TypeVar("G", bound="Game")

class Level(Generic[G]):
	game: G
	game_objects: list[GameObject]
	elements: list
	shift: Vec2D | None
	time: float
	collision_pairs: set[tuple[GameObject, GameObject]]
	to_add: list[GameObject]
	callbacks: list[Callable[[], None]]

	def __init__(self, game):
		self.game = game
		self.game_objects = []
		self.elements = []
		self.shift = None
		self.time = 0
		self.collision_pairs = set()
		self.to_add = []
		self.callbacks = []

	def update(self, dt):
		self.time += dt
		for callback in self.callbacks:
			callback()
		self.callbacks.clear()
		for obj in self.game_objects:
			obj.update(dt)
		self.check_collisions()
		to_remove = [obj for obj in self.game_objects if obj.dead]
		for obj in to_remove:
			obj.delete()
			self.game_objects.remove(obj)
		for obj in self.game_objects:
			obj.update_sprite()
		self.game_objects.extend(self.to_add)
		self.to_add.clear()

	def check_collisions(self):
		new_collision_pairs = set()
		for i, obj1 in enumerate(self.game_objects[:-1]):
			for obj2 in self.game_objects[i + 1:]:
				if not obj1.dead and not obj2.dead and obj1.collides_with(obj2):
					is_new = (obj1, obj2) not in self.collision_pairs
					obj1.handle_collision_with(obj2, is_new)
					obj2.handle_collision_with(obj1, is_new)
					new_collision_pairs.add((obj1, obj2))
		self.collision_pairs = new_collision_pairs

	def spawn(self, obj):
		self.to_add.append(obj)

	def set_music_volume(self, volume):
		del volume

	def run(self):
		for obj in self.game_objects:
			for handler in obj.event_handlers:
				self.game.game_window.push_handlers(handler)

	def send_message(self, sender, filter, message):
		for obj in self.game_objects:
			if obj is not sender and filter(obj):
				obj.handle_message(sender, message)

	def next_iteration(self, callback):
		self.callbacks.append(callback)

	def delete(self):
		for obj in self.game_objects:
			for handler in obj.event_handlers:
				self.game.game_window.remove_handlers(handler)
			obj.delete()
		self.game_objects.clear()
		for el in self.elements:
			el.delete()
		self.elements.clear()
		self.callbacks.clear()

class Game:
	game_window: Window
	main_batch: Batch
	levels: list[Callable[[Self], Level]]
	level_index: int
	level: Level[Self] | None
	music_volume: float
	sound_volume: float
	dt: float
	paused: bool

	def __init__(self, title, dt=1 / 120):
		self.game_window = Window(width=800, height=600, caption=title)
		self.main_batch = Batch()
		self.levels = []
		self.level_index = -1
		self.music_volume = 1
		self.sound_volume = 1
		self.dt = dt
		self.paused = False

	def update(self, dt):
		if not self.paused:
			assert self.level is not None
			self.level.update(min(dt, self.dt * 5))

	def on_draw(self):
		self.main_batch.draw()

	def set_music_volume(self, volume):
		self.music_volume = volume
		if self.level is not None:
			self.level.set_music_volume(volume)

	def set_sound_volume(self, volume):
		self.sound_volume = volume

	def run(self):
		self.level_index = 0
		self.game_window.push_handlers(self.on_draw)
		self.level = self.levels[0](self)
		assert self.level is not None
		self.level.run()
		schedule_interval(self.update, self.dt)
		app.run()

	def next_level(self):
		assert self.level is not None
		self.level.delete()
		self.level_index += 1
		self.level = self.levels[self.level_index](self)
		self.level.run()

	def pause(self):
		self.paused = True

	def unpause(self):
		self.paused = False

class Form(EventDispatcher, Generic[G]):
	game: G
	frame: Frame
	width: int
	height: int
	group: Group
	widgets: list[WidgetBase]
	elements: list

	def __init__(self, game, title, width, height, close_button_image, font_name=None, order=1):
		self.game = game
		self.frame = Frame(game.game_window)
		self.width = width
		self.height = height
		self.group = Group(order=order)
		self.elements = []
		self.widgets = []
		rectangle = Rectangle(0, 0, game.game_window.width, game.game_window.height, color=(0, 0, 0, 50), batch=game.main_batch, group=self.group)
		self.elements.append(rectangle)
		x = (game.game_window.width - width) / 2
		y = (game.game_window.height - height) / 2
		rectangle = Rectangle(x, y, width, height, color=(255, 0, 255, 227), batch=game.main_batch, group=self.group)
		self.elements.append(rectangle)
		title_label = Label(
			text=title,
			font_name=font_name,
			font_size=20,
			x=game.game_window.width / 2,
			y=y + height - 16,
			anchor_x="center",
			anchor_y="top",
			batch=self.game.main_batch,
			group=self.group
		)
		self.elements.append(title_label)
		close_button = PushButton(
			x + width - 40,
			y + height - 40,
			close_button_image,
			close_button_image,
			batch=game.main_batch,
			group=self.group
		)
		close_button.set_handler("on_press", self.on_close_button_press)
		self.add_widget(close_button)

	def add_widget(self, widget):
		self.frame.add_widget(widget)
		widget.parent = self.frame
		self.widgets.append(widget)

	def update(self, dt):
		del dt

	def delete(self):
		self.frame.enable = False
		for w in self.widgets:
			if isinstance(w, PushButton):
				w._sprite.delete()
			elif isinstance(w, Slider):
				w._base_spr.delete()
				w._knob_spr.delete()
		for e in self.elements:
			e.delete()

	def on_close_button_press(self, _):
		self.delete()
		self.dispatch_event("on_close", self)

Form.register_event_type("on_close")
