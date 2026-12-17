"""Front twin-lamp housings and four compact, aimed tree lights."""
from atelier import *
from craft import Mesh,MAT
def from_web(q):
 x,h,z=q
 return Vector((x,-z,h))

def install_fixtures():
 rear=S.objects['SM_Floodlights']
 # Match the building grid by turning the assembly around the monument.
 # Rotate both the mounting brackets and the slanted faces of the lenses.
 front=rear.copy();front.name='SM_Floodlights.Front'
 rear.users_collection[0].objects.link(front)
 front.matrix_world=Matrix.Rotation(math.pi,4,'Z')@rear.matrix_world
 lights=json.loads((D/'source/lamps.json').read_text(encoding='utf8'))
 assert len(lights)==24
 for name in ('aludk','steel','glasslt','bronze'):
  MAT[name]=(bpy.data.materials['S_'+name],1.)
 for j,(_,p,aim,*_) in enumerate(lights[8:12]):
  lens=from_web(p);direction=(from_web(aim)-lens).normalized()
  base=lens-direction*.073
  floor=.269 if j in (1,2) else .032
  mesh=Mesh()
  mesh.lathe(base.x,base.y,[(.079,floor),(.079,floor+.015),(.073,floor+.022)],'aludk',24)
  mesh.tube([Vector((base.x,base.y,floor+.011)),base+Vector((0,0,.015))],.019,'steel',10)
  def cylinder(lo,hi,radius,mat):
   mesh.tube([lens+direction*lo,lens+direction*hi],radius,mat,28)
  cylinder(-.079,-.015,[.052,.068],'aludk')
  cylinder(-.018,-.009,.070,'bronze')
  cylinder(-.009,-.003,.066,'aludk')
  cylinder(-.003,0.,.052,'glasslt')
  mesh.make('TreeLamps.%d'%j,coll('PROPS'),41)
 bpy.context.view_layer.update()
 note('fixtures',rear.name,front.name,'and four tree uplights')
