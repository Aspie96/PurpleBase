from collections.abc import Sequence
from enum import Enum
import math
from typing import NamedTuple

Direction = Enum("Direction", [
	"RIGHT",
	"UP",
	"LEFT",
	"DOWN"
])

class Vec2D(NamedTuple):
	x: float
	y: float

	def __add__(self, other):
		return Vec2D(self.x + other[0], self.y + other[1])

	def __radd__(self, other):
		return Vec2D(other[0] + self.x, other[1] + self.y)

	def __sub__(self, other):
		return Vec2D(self.x - other[0], self.y - other[1])

	def __rsub__(self, other):
		return Vec2D(other[0] - self.x, other[1] - self.y)

	def __mul__(self, other):
		if isinstance(other, Sequence):
			return Vec2D(self.x * other[0], self.y * other[1])
		return Vec2D(self.x * other, self.y * other)

	def __rmul__(self, other):
		if isinstance(other, Sequence):
			return Vec2D(other[0] * self.x, other[1] * self.y)
		return Vec2D(other * self.x, other * self.y)

	def __truediv__(self, other):
		if isinstance(other, Sequence):
			return Vec2D(self.x / other[0], self.y / other[1])
		return Vec2D(self.x / other, self.y / other)

	def __neg__(self):
		return Vec2D(-self.x, -self.y)

	def __pos__(self):
		return self

	def __pow__(self, other):
		return Vec2D(self.x ** other, self.y ** other)

	def norm(self):
		return (self.x ** 2 + self.y ** 2) ** 0.5

	def squared_norm(self):
		return self.x ** 2 + self.y ** 2

	def dist(self, other):
		return (self - other).norm()

	def dot(self, other):
		return self.x * other.x + self.y * other.y

	def round(self):
		return Vec2D(round(self.x), round(self.y))

	def angle(self, other):
		return math.atan2(self.y * other.x - self.x * other.y, self.dot(other))

	def rotate(self, angle):
		sin = math.sin(angle)
		cos = math.cos(angle)
		x = self.x * cos - self.y * sin
		y = self.x * sin + self.y * cos
		return Vec2D(x, y)

class Transform2D:
	pos: Vec2D
	scale: float

	def __init__(self, pos, scale=1):
		self.pos = Vec2D(*pos)
		self.scale = scale

	def apply(self, vec):
		return Vec2D(*vec) * self.scale + self.pos

	def reverse(self, vec):
		return (Vec2D(*vec) - self.pos) / self.scale

	def apply_scale(self, val):
		return val * self.scale

	def reverse_scale(self, val):
		return val / self.scale
