import bpy
import math
import os

# 1. Reset Scene
bpy.ops.wm.read_factory_settings(use_empty=True)

scene = bpy.context.scene
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 75   # Fast render (810x1440)
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 600                     # 25-second clip at 24fps

# Render Engine Setup (Blender 5.0.1 + PNG frames for FFmpeg)
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 8
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(os.getcwd(), 'frames', 'frame_')

# 2. Dark Submarine Background
world = bpy.data.worlds.new("SubWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.015, 0.03, 0.06, 1.0)
bg.inputs['Strength'].default_value = 0.8

# 3. Helper Functions
def create_flat_mat(name, color, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = 0.85
    bsdf.inputs["Emission Color"].default_value = color
    bsdf.inputs["Emission Strength"].default_value = emission
    return mat

def smooth_obj(obj):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.shade_smooth()

mat_metal = create_flat_mat("Metal", (0.12, 0.16, 0.22, 1.0))
mat_red_glow = create_flat_mat("RedGlow", (0.95, 0.03, 0.03, 1.0), emission=2.2)
mat_skin = create_flat_mat("Skin", (0.95, 0.80, 0.68, 1.0))
mat_uniform = create_flat_mat("Uniform", (0.07, 0.16, 0.34, 1.0))
mat_cap = create_flat_mat("Cap", (0.04, 0.08, 0.18, 1.0))
mat_black = create_flat_mat("Black", (0.01, 0.01, 0.01, 1.0))

# 4. Control Console & Red Launch Button
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.5, 0.4))
console = bpy.context.active_object
console.scale = (2.8, 1.2, 0.8)
console.data.materials.append(mat_metal)

# Red Button Base
bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=0.15, location=(0, 1.2, 0.85))
btn_base = bpy.context.active_object
btn_base.data.materials.append(mat_black)
smooth_obj(btn_base)

# Glowing Red Button
bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.2, location=(0, 1.2, 0.95))
button = bpy.context.active_object
button.data.materials.append(mat_red_glow)
smooth_obj(button)

# Subtle Button Pulse over 25 seconds
for f in range(1, 601, 60):
    button.location.z = 0.95 if (f // 60) % 2 == 0 else 0.92
    button.keyframe_insert(data_path="location", frame=f)

# 5. Officer Character (Torso, Head, Cap, Eyes, Hands)
bpy.ops.mesh.primitive_cylinder_add(radius=0.36, depth=1.0, location=(0, 2.3, 1.0))
torso = bpy.context.active_object
torso.data.materials.append(mat_uniform)
smooth_obj(torso)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.32, location=(0, 2.3, 1.72))
head = bpy.context.active_object
head.data.materials.append(mat_skin)
smooth_obj(head)

# Naval Cap
bpy.ops.mesh.primitive_cylinder_add(radius=0.34, depth=0.14, location=(0, 2.3, 1.98))
cap_top = bpy.context.active_object
cap_top.data.materials.append(mat_cap)
smooth_obj(cap_top)

bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 2.04, 1.93))
cap_visor = bpy.context.active_object
cap_visor.scale = (0.48, 0.25, 0.04)
cap_visor.data.materials.append(mat_black)

# Eyes
for x_off in (-0.11, 0.11):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(x_off, 1.99, 1.76))
    eye = bpy.context.active_object
    eye.data.materials.append(mat_black)
    smooth_obj(eye)

# Left Arm & Hand (resting)
bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.75, location=(-0.44, 2.2, 1.15), rotation=(math.radians(20), 0, math.radians(-10)))
l_arm = bpy.context.active_object
l_arm.data.materials.append(mat_uniform)
smooth_obj(l_arm)

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(-0.50, 2.06, 0.85))
l_hand = bpy.context.active_object
l_hand.data.materials.append(mat_skin)
smooth_obj(l_hand)

# Right Arm Pivot at Shoulder
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0.40, 2.25, 1.38))
r_pivot = bpy.context.active_object

bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=0.95, location=(0.40, 1.85, 1.25), rotation=(math.radians(72), 0, math.radians(16)))
r_arm = bpy.context.active_object
r_arm.data.materials.append(mat_uniform)
smooth_obj(r_arm)
r_arm.parent = r_pivot

bpy.ops.mesh.primitive_uv_sphere_add(radius=0.095, location=(0.24, 1.40, 1.12))
r_hand = bpy.context.active_object
r_hand.data.materials.append(mat_skin)
smooth_obj(r_hand)
r_hand.parent = r_pivot

# 25-Second Hand Animation (Reach -> Hover & Tremble -> Pull Back)
r_pivot.rotation_euler = (math.radians(-18), 0, math.radians(-10))
r_pivot.keyframe_insert(data_path="rotation_euler", frame=1)

r_pivot.rotation_euler = (math.radians(-15), 0, math.radians(-8))
r_pivot.keyframe_insert(data_path="rotation_euler", frame=144)

# Reaching toward button
r_pivot.rotation_euler = (math.radians(2), 0, math.radians(8))
r_pivot.keyframe_insert(data_path="rotation_euler", frame=300)

# Hover & slight tremble (moral dilemma)
for f, angle in [(330, 0), (360, 3), (390, 0), (420, 4), (450, 1), (480, 3)]:
    r_pivot.rotation_euler = (math.radians(angle), 0, math.radians(8))
    r_pivot.keyframe_insert(data_path="rotation_euler", frame=f)

# Pull back (decides not to press)
r_pivot.rotation_euler = (math.radians(-16), 0, math.radians(-8))
r_pivot.keyframe_insert(data_path="rotation_euler", frame=600)

# 6. Camera Animation (Slow Push-in -> Side Tension -> Pull Back)
bpy.ops.object.camera_add(location=(0.15, -0.60, 1.60), rotation=(math.radians(82), 0, math.radians(4)))
cam = bpy.context.active_object
scene.camera = cam

cam.location = (0.15, -0.60, 1.60)
cam.keyframe_insert(data_path="location", frame=1)

cam.location = (0.28, -0.15, 1.48)
cam.keyframe_insert(data_path="location", frame=300)

cam.location = (0.35, -0.05, 1.45)
cam.keyframe_insert(data_path="location", frame=480)

cam.location = (0.15, -0.55, 1.58)
cam.keyframe_insert(data_path="location", frame=600)

# 7. Blinking Red Alarm Light
bpy.ops.object.light_add(type='POINT', location=(0, 1.2, 1.2))
red_light = bpy.context.active_object
red_light.data.color = (1.0, 0.1, 0.1)

# Slow blink first half, fast blink during dilemma, calm down at end
for f in range(1, 300, 48):
    red_light.data.energy = 80 if (f // 48) % 2 == 0 else 25
    red_light.data.keyframe_insert(data_path="energy", frame=f)

for f in range(300, 492, 18):
    red_light.data.energy = 110 if (f // 18) % 2 == 0 else 20
    red_light.data.keyframe_insert(data_path="energy", frame=f)

red_light.data.energy = 40
red_light.data.keyframe_insert(data_path="energy", frame=600)

# Soft Key Light
bpy.ops.object.light_add(type='AREA', location=(1.8, 0.2, 2.8), rotation=(math.radians(55), 0, math.radians(35)))
key_light = bpy.context.active_object
key_light.data.energy = 80
key_light.data.color = (0.75, 0.88, 1.0)
bpy.ops.render.render(animation=True)
