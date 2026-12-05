"""Luz del papel arrugado para la prueba de tema «papel y bic» (assets/papel/papel-luz.svg).
Es un gris centrado en el 50 % que va encima de toda la página con mix-blend-mode: hard-light,
así que aclara y oscurece por igual el fondo, el texto y las pintaderas según la faceta.
Malla de triángulos con relieve al azar, sombreada con una luz de arriba a la izquierda y difuminada,
con los pliegues como líneas finas y un grano de papel encima. Es un mosaico de 900 px sin costuras.

    python -I herramientas/papel.py assets/papel/papel-luz.svg [semilla]
"""
import random, math, sys
random.seed(int(sys.argv[2]) if len(sys.argv)>2 else 5)
T=900; N=13; c=T/N
J=0.42*c
# vértices con desplazamiento periódico (mosaico sin costuras)
off={}; h={}
for i in range(N):
    for j in range(N):
        off[i,j]=(random.uniform(-J,J), random.uniform(-J,J)); h[i,j]=random.uniform(-1,1)*45
def V(i,j):
    a,b=i%N,j%N; dx,dy=off[a,b]
    return (i*c+dx, j*c+dy, h[a,b])
L=(-0.55,-0.65,0.52); n=math.sqrt(sum(x*x for x in L)); L=tuple(x/n for x in L)
def tono(p,q,r):
    u=[q[k]-p[k] for k in range(3)]; v=[r[k]-p[k] for k in range(3)]
    nx=u[1]*v[2]-u[2]*v[1]; ny=u[2]*v[0]-u[0]*v[2]; nz=u[0]*v[1]-u[1]*v[0]
    if nz<0: nx,ny,nz=-nx,-ny,-nz
    m=math.sqrt(nx*nx+ny*ny+nz*nz); d=(nx*L[0]+ny*L[1]+nz*L[2])/m
    # gris centrado en el 50 %: por encima aclara, por debajo oscurece (se usa en «luz fuerte»)
    v=int(max(0,min(255,132+38*(d-0.55))))
    return "#%02x%02x%02x"%(v,v,v)
F=lambda v:("%.1f"%v).rstrip('0').rstrip('.')
polys=[]
diag={(i,j):random.random()<0.5 for i in range(N) for j in range(N)}
lineas=[]
for i in range(-2,N+2):
    for j in range(-2,N+2):
        a,b,cc,d=V(i,j),V(i+1,j),V(i+1,j+1),V(i,j+1)
        tris=[(a,b,cc),(a,cc,d)] if diag[i%N,j%N] else [(a,b,d),(b,cc,d)]
        for t in tris:
            col=tono(*t); pts=" ".join(F(p[0])+","+F(p[1]) for p in t)
            polys.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="0.8"/>'%(pts,col,col))
        # pliegue: la diagonal de cada celda, como línea fina
        p,q=(a,cc) if diag[i%N,j%N] else (b,d)
        lineas.append('M%s %sL%s %s'%(F(p[0]),F(p[1]),F(q[0]),F(q[1])))
svg=('<svg xmlns="http://www.w3.org/2000/svg" width="900" height="900" viewBox="0 0 900 900">'
     '<filter id="g" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3" stitchTiles="stitch"/>'
     '<feColorMatrix values="0.5 0 0 0 0.25  0.5 0 0 0 0.25  0.5 0 0 0 0.25  0 0 0 0 0.22"/></filter>'
     '<filter id="s" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="5"/></filter>'
     '<g filter="url(#s)">' + "".join(polys) + '</g>'
     '<path d="%s" fill="none" stroke="#ffffff" stroke-opacity="0.35" stroke-width="1.1" stroke-linecap="round"/>' % "".join(lineas) +
     '<path d="%s" fill="none" stroke="#000000" stroke-opacity="0.12" stroke-width="0.9" transform="translate(1.2 1.2)"/>' % "".join(lineas) +
     '<rect width="900" height="900" filter="url(#g)"/></svg>')
open(sys.argv[1],'w').write(svg); print(len(svg))
