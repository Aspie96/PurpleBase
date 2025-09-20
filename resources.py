import os
import sys
import pyglet
from pyglet import font, gl

def center_image(image):
    image.anchor_x = image.width / 2
    image.anchor_y = image.height / 2

top_path = os.path.dirname(os.path.abspath(__file__))

resources_path = os.path.join(top_path, "resources")

if getattr(sys, "frozen", False):
    exec_dir = os.path.dirname(sys.executable)
else:
    exec_dir = top_path

music_dir = os.path.join(exec_dir, "music")

pyglet.resource.path = [resources_path, music_dir]
pyglet.resource.reindex()

icon_image = pyglet.resource.image("icon.png")
texture = icon_image.get_texture()
gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MAG_FILTER, gl.GL_NEAREST)

block03_01_image = pyglet.resource.image("block03_01.png")
texture = block03_01_image.get_texture()
gl.glTexParameteri(gl.GL_TEXTURE_2D, gl.GL_TEXTURE_MAG_FILTER, gl.GL_NEAREST)
texture.width *= 2
texture.height *= 2
center_image(block03_01_image)

block03_02_image = pyglet.resource.image("block03_02.png")
texture = block03_02_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(block03_02_image)

block03_03_image = pyglet.resource.image("block03_03.png")
texture = block03_03_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(block03_03_image)

block03_04_image = pyglet.resource.image("block03_04.png")
texture = block03_04_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(block03_04_image)

block03_05_image = pyglet.resource.image("block03_05.png")
texture = block03_05_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(block03_05_image)

block_small01_01_image = pyglet.resource.image("block_small01_01.png")
texture = block_small01_01_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(block_small01_01_image)

block_small01_02_image = pyglet.resource.image("block_small01_02.png")
texture = block_small01_02_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(block_small01_02_image)

block_small01_03_image = pyglet.resource.image("block_small01_03.png")
texture = block_small01_03_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(block_small01_03_image)

block_small01_04_image = pyglet.resource.image("block_small01_04.png")
texture = block_small01_04_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(block_small01_04_image)

block_small01_05_image = pyglet.resource.image("block_small01_05.png")
texture = block_small01_05_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(block_small01_05_image)

ladder_image = pyglet.resource.image("ladder.png")
texture = ladder_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(ladder_image)
center_image(ladder_image)

door01_open_image = pyglet.resource.image("door01_open.png")
texture = door01_open_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(door01_open_image)

door01_closed_image = pyglet.resource.image("door01_closed.png")
texture = door01_closed_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(door01_closed_image)

player05_image = pyglet.resource.image("player05.png")
texture = player05_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(player05_image)

player05_left_image = pyglet.resource.image("player05_left.png")
texture = player05_left_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(player05_left_image)

player05_right_image = pyglet.resource.image("player05_right.png")
texture = player05_right_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(player05_right_image)

player05_up_image = pyglet.resource.image("player05_up.png")
texture = player05_up_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(player05_up_image)

player05_down_image = pyglet.resource.image("player05_down.png")
texture = player05_down_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(player05_down_image)

coin03_image = pyglet.resource.image("coin03.png")
texture = coin03_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(coin03_image)

coin_small01_image = pyglet.resource.image("coin_small01.png")
texture = coin_small01_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(coin_small01_image)

red_dot01_image = pyglet.resource.image("red_dot01.png")
texture = red_dot01_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(red_dot01_image)

moon01_image = pyglet.resource.image("moon01.png")
texture = moon01_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(moon01_image)

scorer_base_image = pyglet.resource.image("scorer_base.png")
texture = scorer_base_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(scorer_base_image)

scorer_slider_image = pyglet.resource.image("scorer_slider.png")
texture = scorer_slider_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(scorer_slider_image)

level_upgrader01_image = pyglet.resource.image("level_upgrader01.png")
texture = level_upgrader01_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(level_upgrader01_image)

bead_large01_image = pyglet.resource.image("bead_large01.png")
texture = bead_large01_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(bead_large01_image)

bead_large02_image = pyglet.resource.image("bead_large02.png")
texture = bead_large02_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(bead_large02_image)

bead_medium01_image = pyglet.resource.image("bead_medium01.png")
texture = bead_medium01_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(bead_medium01_image)

bead_medium02_image = pyglet.resource.image("bead_medium02.png")
texture = bead_medium02_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(bead_medium02_image)

bead_small01_image = pyglet.resource.image("bead_small01.png")
texture = bead_small01_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(bead_small01_image)

bead_small02_image = pyglet.resource.image("bead_small02.png")
texture = bead_small02_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(bead_small02_image)

cloud01_image = pyglet.resource.image("cloud01.png")
texture = cloud01_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(cloud01_image)

cloud02_image = pyglet.resource.image("cloud02.png")
texture = cloud02_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(cloud02_image)

cloud03_image = pyglet.resource.image("cloud03.png")
texture = cloud03_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(cloud03_image)

horizontal_bar_image = pyglet.resource.image("horizontal_bar.png")
texture = horizontal_bar_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(horizontal_bar_image)

toggle_on_image = pyglet.resource.image("gui/toggle_on.png")
texture = toggle_on_image.get_texture()
texture.width *= 2
texture.height *= 2

toggle_off_image = pyglet.resource.image("gui/toggle_off.png")
texture = toggle_off_image.get_texture()
texture.width *= 2
texture.height *= 2

slider_base_image = pyglet.resource.image("gui/slider_base.png")
texture = slider_base_image.get_texture()
texture.width *= 2
texture.height *= 2

slider_knob_image = pyglet.resource.image("gui/slider_knob.png")
texture = slider_knob_image.get_texture()
texture.width *= 2
texture.height *= 2

close_button_image = pyglet.resource.image("gui/close_button.png")
texture = close_button_image.get_texture()
texture.width *= 2
texture.height *= 2

scrollbar_down_button_image = pyglet.resource.image("gui/scrollbar_down_button.png")
texture = scrollbar_down_button_image.get_texture()
texture.width *= 2
texture.height *= 2

scrollbar_up_button_image = pyglet.resource.image("gui/scrollbar_up_button.png")
texture = scrollbar_up_button_image.get_texture()
texture.width *= 2
texture.height *= 2

menu_button_image = pyglet.resource.image("gui/menu_button.png")
texture = menu_button_image.get_texture()
texture.width *= 2
texture.height *= 2

info_button_image = pyglet.resource.image("gui/info_button.png")
texture = info_button_image.get_texture()
texture.width *= 2
texture.height *= 2

large_air_balloon_image = pyglet.resource.image("large_air_balloon.png")
texture = large_air_balloon_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(large_air_balloon_image)

hot_air_balloon02_animation = pyglet.resource.animation("hot_air_balloon02.gif")
for frame in hot_air_balloon02_animation.frames:
    frame.duration = 0.5
    texture = frame.image.get_texture()
    texture.width *= 2
    texture.height *= 2
    center_image(frame.image)

hot_air_balloon02_down_animation = pyglet.resource.animation("hot_air_balloon02_down.gif")
for frame in hot_air_balloon02_down_animation.frames:
    frame.duration = 0.5
    texture = frame.image.get_texture()
    texture.width *= 2
    texture.height *= 2
    center_image(frame.image)

hot_air_balloon02_up_image = pyglet.resource.image("hot_air_balloon02_up.png")
texture = hot_air_balloon02_up_image.get_texture()
texture.width *= 2
texture.height *= 2
center_image(hot_air_balloon02_up_image)

jump_sound = pyglet.resource.media("InterfaceSounds/drop_001.ogg", streaming=False)
coin_sound = pyglet.resource.media("InterfaceSounds/select_007.ogg", streaming=False)
form_open_sound = pyglet.resource.media("InterfaceSounds/click_002.ogg", streaming=False)
form_closed_sound = pyglet.resource.media("InterfaceSounds/click_001.ogg", streaming=False)
level_sound = pyglet.resource.media("InterfaceSounds/confirmation_002.ogg", streaming=False)
red_dot_sound = pyglet.resource.media("InterfaceSounds/toggle_002.ogg", streaming=False)
horizontal_bar_sound = pyglet.resource.media("InterfaceSounds/error_003.ogg", streaming=False)

music_files = {
    "music01": "fallback_music.mp3",
    "music02": "fallback_music.mp3",
    "music03": "fallback_music.mp3",
    "music04": "fallback_music.mp3"
}

if os.path.isdir(music_dir):
    music_list = os.listdir(music_dir)
    for f in music_list:
        parts = f.split(".")
        if (len(parts) == 1 or len(parts) == 2) and parts[0] in music_files:
            music_files[parts[0]] = f

music01 = pyglet.resource.media(music_files["music01"])
music02 = pyglet.resource.media(music_files["music02"])
music03 = pyglet.resource.media(music_files["music03"])
music04 = pyglet.resource.media(music_files["music04"])

font.add_file(os.path.join(resources_path, "Bore Blasters 16.ttf"))
main_font = "Bore Blasters 16"
