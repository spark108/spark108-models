"""Render the exported OBJ and its atlas, including the inventory sprite."""
import sys
import math
from pathlib import Path
import bpy
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).parent))
from mesh import ROOT, OUT, NAME, ASSETS

if '--' in sys.argv:
    NAME = sys.argv[sys.argv.index('--')+1]

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 4
sc.cycles.max_bounces = 0
sc.cycles.use_denoising = False
sc.view_settings.view_transform = 'Standard'
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.world = bpy.data.worlds.new('Studio')
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.58,.64,.84,1)
bpy.ops.wm.obj_import(filepath=str(OUT/(NAME+'.obj')),forward_axis='NEGATIVE_Z',up_axis='Y')
mesh = bpy.context.object
height = max((mesh.matrix_world @ Vector(p)).z for p in mesh.bound_box)
mat = mesh.data.materials[0]
nodes = mat.node_tree.nodes
links = mat.node_tree.links
tex = next(n for n in nodes if n.type=='TEX_IMAGE')
tex.interpolation = 'Closest'
emission = nodes.new('ShaderNodeEmission')
links.new(tex.outputs['Color'],emission.inputs['Color'])
links.new(emission.outputs[0],nodes.get('Material Output').inputs[0])
bpy.ops.object.camera_add()
sc.camera = cam = bpy.context.object
cam.data.type = 'ORTHO'

def render(name, yaw, tilt, w, h, size=1.98, sprite=False):
    target = (0,0,height/2)
    a,e = map(math.radians,(yaw,tilt))
    cam.location = Vector(target)+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*6
    cam.rotation_euler = (Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = size * height/1.8
    sc.render.resolution_x,sc.render.resolution_y = w,h
    dest = ASSETS/'textures/blocks' if sprite else ROOT/'build/preview'/NAME
    dest.mkdir(parents=True,exist_ok=True)
    sc.render.filepath = str(dest/(name+'.png'))
    sc.render.film_transparent = sprite
    bpy.ops.render.render(write_still=True)

render('front',0,3,1000,1440)
render('quarter',36,9,800,1024)
render('back',161,5,700,920)
render('side',-84,4,650,920)
sc.cycles.samples=32
render(NAME,10,5,64,64,1.88,sprite=True)

