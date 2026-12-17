"""Assemble a self-contained master from the existing Cheongju survey."""
from daylight import *
from orchard import *
from cycle import bicycle,BIKE
from planting import replant
def finish():
 S.use_nodes=True;nt=S.node_tree;nt.nodes.clear()
 def compositor(t,x):
  n=nt.nodes.new('CompositorNode'+t);n.location=(x,40);return n
 src=compositor('RLayers',-360)
 bloom=compositor('Glare',-10)
 bloom.glare_type='FOG_GLOW';bloom.quality='HIGH'
 for key,val in [('Threshold',1.46),('Strength',.19),('Size',.6)]:
  if key in bloom.inputs:bloom.inputs[key].default_value=val
 out=compositor('Composite',281)
 nt.links.new(src.outputs[0],bloom.inputs[0]);nt.links.new(bloom.outputs[0],out.inputs[0])
 S.view_settings.exposure=.065
def assemble():
 clean();studio();daylight();weather();board();paving();trees();autumn();bicycle();replant();mist()
 finish()
 bpy.data.orphans_purge(do_recursive=True)
 note('assembled',len(S.objects),len(bpy.data.images))
def save(out):
 bpy.ops.object.select_all(action='DESELECT')
 bpy.context.view_layer.objects.active=S.camera
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
 note('saved',out)
if __name__=='__main__':
 assemble()
 save(W/'studio.blend')
