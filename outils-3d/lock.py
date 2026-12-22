from base import *; s=reset(260,260,48); from sets import *
s.render.film_transparent=True; world((.8,.8,.85),.5); light('AREA',(-2,-3,3),(0,0,0),160,1.5,(1,.93,.8)); light('AREA',(3,-2,1),(0,0,0),50,1,(.8,.9,1))
br=nodes('br',lambda T,b,tc:(lambda n:(T.links.new(ramp(T,n.outputs[0],[(.35,(.42,.22,.04)),(.65,(.86,.52,.13))]),b.inputs['Base Color']),bump(T,b,n.outputs[0],.12,.02)))(N(T,'TexNoise',{'Vector':tc.outputs['Object'],'Scale':5,'Detail':9})),.27,Metallic=1); st=P('st',(.6,.6,.62),.2,1); dk=P('d',(.01,.008,.006),.6)
box((0,0,-.35),(1.05,.36,.85),br,.09); o=lathe([(0,0),(.13,0),(.13,.03),(.16,.03),(.16,0)],br); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-.185,-.28); o=lathe([(0,.0),(.055,0)],dk); o.rotation_euler=(math.pi/2,0,0); o.location=(0,-.22,-.26); box((0,-.2,-.38),(.05,.04,.18),dk)
cam((-.5,-6,.5),(0,0,.0),105)
import sys
a=[(-.33*1,0,-.1),(-.33,0,.3)]+[(-.33*math.cos(t),0,.35+.33*math.sin(t)) for t in np.linspace(0,math.pi,9)]+[(.33,0,.3),(.33,0,-.1)]
o=tube(a,.075,st); render('./lock.png'); bpy.data.objects.remove(o)
a=[(-.33+.0,0,-.1),(-.33,0,.52)]+[(-.33+(.33-.33*math.cos(t))*.72,(.33-.33*math.cos(t))*-.7,.57+.33*math.sin(t)) for t in np.linspace(0,math.pi,9)]+[(.145,-.46,.35)]
tube(a,.075,st); render('./lock_open.png')
