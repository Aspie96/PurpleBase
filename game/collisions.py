import abc
from .common import Vec2D

class Collider(metaclass=abc.ABCMeta):
	def update(self, trans):
		del trans

	@abc.abstractmethod
	def collides_with(self, other) -> bool:
		...

	@abc.abstractmethod
	def collision_vector(self, other) -> tuple[Vec2D, Vec2D]:
		...

class CircleCollider(Collider):
	center: Vec2D
	rad: float
	_trans_center: Vec2D
	_trans_rad: float

	def __init__(self, center, rad):
		self.center = Vec2D(*center)
		self.rad = rad
		self._trans_center = self.center
		self._trans_rad = rad

	def update(self, trans):
		self._trans_center = trans.apply(self.center)
		self._trans_rad = trans.apply_scale(self.rad)

	def collides_with(self, other):
		if isinstance(other, CircleCollider):
			diff = self._trans_center - other._trans_center
			return diff.squared_norm() < (self._trans_rad + other._trans_rad) ** 2
		else:
			return other.collides_with(self)

	def collision_vector(self, other):
		if isinstance(other, CircleCollider):
			diff = other._trans_center - self._trans_center
			dist = diff.norm()
			tot_rad = self._trans_rad + other._trans_rad
			norm = dist - tot_rad
			vers = diff / dist
			vec = vers * norm
			return vec, vers
		else:
			vec, vers = other.collision_vector(self)
			return -vec, -vers

class RectCollider(Collider):
	xy: Vec2D
	XY: Vec2D
	_trans_xy: Vec2D
	_trans_XY: Vec2D
	_trans_Xy: Vec2D
	_trans_xY: Vec2D

	def __init__(self, xy, XY):
		(x, y), (X, Y) = xy, XY
		self.xy = Vec2D(min(x, X), min(y, Y))
		self.XY = Vec2D(max(x, X), max(y, Y))
		self._trans_xy = self.xy
		self._trans_XY = self.XY
		self._trans_Xy = Vec2D(self.XY.x, self.xy.y)
		self._trans_xY = Vec2D(self.xy.x, self.XY.y)

	def update(self, trans):
		self._trans_xy = trans.apply(self.xy)
		self._trans_XY = trans.apply(self.XY)
		Xy = Vec2D(self.XY.x, self.xy.y)
		self._trans_Xy = trans.apply(Xy)
		xY = Vec2D(self.xy.x, self.XY.y)
		self._trans_xY = trans.apply(xY)

	def collides_with(self, other):
		(self_x, self_y), (self_X, self_Y) = self._trans_xy, self._trans_XY
		if isinstance(other, RectCollider):
			(other_x, other_y), (other_X, other_Y) = other._trans_xy, other._trans_XY
			return other_x < self_X and other_X > self_x and other_y < self_Y and other_Y > self_y
		if isinstance(other, CircleCollider):
			(other_center_x, other_center_y), other_rad = other._trans_center, other._trans_rad
			if self_x < other_center_x < self_X and self_y < other_center_y < self_Y:
				return True
			if other_center_x < self_x:
				best_x = self_x
			else:
				best_x = min(other_center_x, self_X)
			if other_center_y < self_y:
				best_y = self_y
			else:
				best_y = min(other_center_y, self_Y)
			return (other_center_x - best_x) ** 2 + (other_center_y - best_y) ** 2 < other_rad ** 2
		return other.collides_with(self)

	def collision_vector(self, other):
		(self_x, self_y), (self_X, self_Y) = self._trans_xy, self._trans_XY
		if isinstance(other, CircleCollider):
			other_center, other_rad = other._trans_center, other._trans_rad
			if self_x < other_center.x < self_X and self_y < other_center.y < self_Y:
				diff_x = other_center.x - self_x
				diff_X = self_X - other_center.x
				diff_y = other_center.y - self_y
				diff_Y = self_Y - other_center.y
				if diff_x < min(diff_X, diff_y, diff_Y):
					return Vec2D(diff_x + other_rad, 0), Vec2D(1, 0)
				if diff_X < min(diff_y, diff_Y):
					return Vec2D(-diff_X - other_rad, 0), Vec2D(-1, 0)
				if diff_y < diff_Y:
					return Vec2D(0, diff_Y + other_rad), Vec2D(0, 1)
				else:
					return Vec2D(0, -diff_Y - other_rad), Vec2D(0, -1)
			if other_center.x < self_x:
				best_x = self_x
			else:
				best_x = min(other_center.x, self_X)
			if other_center.y < self_y:
				best_y = self_y
			else:
				best_y = min(other_center.y, self_Y)
			best = Vec2D(best_x, best_y)
			diff = other_center - best
			dist = diff.norm()
			norm = dist - other_rad
			vers = diff / dist
			vec = vers * norm
			return vec, vers
		if isinstance(other, RectCollider):
			(other_x, other_y), (other_X, other_Y) = other._trans_xy, other._trans_XY
			if self_X < other_x:
				if self_Y < other_y:
					vec = other._trans_xy - self._trans_XY
					return vec, vec / vec.norm()
				if self_y > other_Y:
					vec = other._trans_xY - self._trans_Xy
					return vec, vec / vec.norm()
				vec = Vec2D(other_x - self_X, 0)
				return vec, vec / abs(other_x - self_X)
			if self_x > other_X:
				if self_Y < other_y:
					vec = other._trans_Xy - self._trans_xY
					return vec, vec / vec.norm()
				if self_y > other_Y:
					vec = other._trans_XY - self._trans_xy
					return vec, vec / vec.norm()
				vec = Vec2D(other_X - self_x, 0)
				return vec, vec / abs(other_X - self_y)
			if self_Y < other_y:
				vec = Vec2D(0, other_y - self_Y)
				return vec, vec / abs(other_y - self_Y)
			if self_y > other_Y:
				vec = Vec2D(0, other_Y - self_y)
				return vec, vec / abs(other_Y - self_y)
			self_center = (self._trans_xy + self._trans_XY) / 2
			other_center = (other._trans_xy + other._trans_XY) / 2
			dist = other_center - self_center
			if dist.x < 0:
				x = other_X - self_x
			else:
				x = other_x - self_X
			if dist.y < 0:
				y = other_Y - self_y
			else:
				y = other_y - self_Y
			if abs(x) < abs(y):
				vec = Vec2D(x, 0)
				return vec, -vec / abs(x)
			vec = Vec2D(0, y)
			return vec, -vec / abs(y)
		vec, vers = other.collision_vector(self)
		return -vec, -vers
