import bpy
import math 
import os


# 1. Reset Scene
bpy.ops.wm.read_factory_settings(use_empty=True)

scene = bpy.context.scene
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 150  # 5-second test clip (150 frames)

# Render Engine Setup (Fast CPU rendering on GitHub Actions)
scene.render.engine = 'BLENDER_EEVEE_NEXT' if bpy.app.version >= (4, 2, 0) else 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.filepath = os.path.join(os.getcwd(), 'output.mp4')





# 2. Dark Submarine Background
world = bpy.data.worlds.new("SubWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.02, 0.04, 0.08, 1.0)
bg.inputs['Strength'].default_value = 0.8

# 3. Helper: Create Toon-Style Flat Material
def create_flat_mat(name, color, emission=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = 1.0
    bsdf.inputs["Emission Color"].default_value = color
    bsdf.inputs["Emission Strength"].default_value = emission
    return mat

mat_metal = create_flat_mat("Metal", (0.12, 0.16, 0.22, 1.0))
mat_red_glow = create_flat_mat("RedGlow", (1.0, 0.05, 0.05, 1.0), emission=8.0)
mat_skin = create_flat_mat("Skin", (0.95, 0.82, 0.72, 1.0))
mat_uniform = create_flat_mat("Uniform", (0.08, 0.18, 0.35, 1.0))
mat_black = create_flat_mat("Black", (0.01, 0.01, 0.01, 1.0))

# 4. Control Console & Red Launch Button
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 1.5, 0.4))
console = bpy.context.active_object
console.scale = (2.8, 1.2, 0.8)
console.data.materials.append(mat_metal)

# Red Button Base
bpy.ops.mesh.primitive_cylinder_add(radius=0.35, depth=0.15, location=(0, 1.2, 0.85))
btn_base = bpy.context.active_object
btn_base.data.materials.append(mat_black)

# Glowing Red Button (Animated pulse)
bpy.ops.mesh.primitive_cylinder_add(radius=0.28, depth=0.2, location=(0, 1.2, 0.95))
button = bpy.context.active_object
button.data.materials.append(mat_red_glow)

# Button Pulse Animation
button.location.z = 0.95
button.keyframe_insert(data_path="location", frame=1)
button.location.z = 0.88
button.keyframe_insert(data_path="location", frame=75)
button.location.z = 0.95
button.keyframe_insert(data_path="location", frame=150)

# 5. Simple 2.5D Officer Character
# Torso (Capsule/Cylinder)
bpy.ops.mesh.primitive_cylinder_add(radius=0.35, depth=1.0, location=(0, 2.3, 1.0))
torso = bpy.context.active_object
torso.data.materials.append(mat_uniform)

# Head (Sphere)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.32, location=(0, 2.3, 1.85))
head = bpy.context.active_object
head.data.materials.append(mat_skin)

# Eyes (Flat Black Discs)
for x_off in (-0.11, 0.11):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, location=(x_off, 1.99, 1.90))
    eye = bpy.context.active_object
    eye.scale = (1.0, 0.3, 1.2)
    eye.data.materials.append(mat_black)

# 6. Lighting
bpy.ops.object.light_add(type='POINT', location=(0, 1.0, 2.5))
key_light = bpy.context.active_object
key_light.data.energy = 120
key_light.data.color = (0.7, 0.85, 1.0)

bpy.ops.object.light_add(type='POINT', location=(0, 1.2, 1.2))
red_light = bpy.context.active_object
red_light.data.energy = 60
red_light.data.color = (1.0, 0.1, 0.1)

# 7. Fast Dynamic Camera (Zoom from Officer to Red Button)
bpy.ops.object.camera_add(location=(0.6, -1.8, 2.0), rotation=(math.radians(78), 0, math.radians(12)))
cam = bpy.context.active_object
scene.camera = cam

# Keyframe 1: Wide Shot of Officer + Console
cam.keyframe_insert(data_path="location", frame=1)
cam.keyframe_insert(data_path="rotation_euler", frame=1)

# Keyframe 2: Fast Dramatic Zoom straight to the Glowing Red Button
cam.location = (0.0, 0.1, 1.55)
cam.rotation_euler = (math.radians(62), 0, 0)
cam.keyframe_insert(data_path="location", frame=90)
cam.keyframe_insert(data_path="rotation_euler", frame=90)

# Hold shot
cam.keyframe_insert(data_path="location", frame=150)

print("Rendering started...")
bpy.ops.render.render(animation=True)
print("Done! Saved to output.mp4")
