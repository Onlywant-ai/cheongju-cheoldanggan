"""Local coordinates for the folded street-tree leaves shared by Blender and WebGL."""
# Leaf templates are triangles around the low central vein. Point zero is
# the attachment to a shoot. Coordinates run along, across and above the vein.
PALM=[(0,0,0),(.154,-.82,.045),(.269,-.467,.096),(.712,-.89,.034),(.561,-.299,.066),
      (1,0,-.075),(.586,.28,.063),(.754,.865,.021),(.238,.478,.082),(.127,.84,.063),(.28,0,-.021)]
OVAL=[(0,0,0),(.35,-.92,.044),(.68,-.88,.08),(1,0,-.03),(.69,.91,.06),(.34,.88,.054),(.513,0,-.03)]
NEEDLE=[(0,0,0),(.39,-1,.02),(1,0,.078),(.42,1,.02)]
def outline(shape):
 if shape is NEEDLE:return [(0,2,1),(0,3,2)]
 last=len(shape)-1
 return [(last,(j+1)%last,j) for j in range(last)]
TEMPLATES={k:(shape,outline(shape),[(.5+.482*y,x) for x,y,z in shape]) for k,shape in [('palm',PALM),('oval',OVAL),('needle',NEEDLE)]}
