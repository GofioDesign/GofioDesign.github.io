"""Latin Tifinagh (7 dic 2026): Julius Sans One con diez letras en su forma tifinagh más parecida.

A ⴷ · C ⵎ · E ⵟ · H ⴼ · I ⵊ · K ⴽ · O ⵙ · Q ⵕ · U ⵡ · X ⵅ (también versalitas y con acento).
Las formas salen de Noto Sans Tifinagh, escaladas a la altura de Julius y adelgazadas a su trazo.
Las dos fuentes son OFL; «Julius» es nombre reservado, por eso la derivada se llama Latin Tifinagh.

  python -I herramientas/latin_tifinagh.py Julius-Sans-One.ttf NotoSansTifinagh.ttf assets/fonts/latin-tifinagh.woff2

Las .ttf de origen se bajan de Google Fonts (no se versionan).
"""
import sys, unicodedata
ORIGEN_JULIUS, ORIGEN_TIFINAGH = sys.argv[1], sys.argv[2]
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.basePen import BasePen
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.geometry.polygon import orient

STEM=48
class Plana(BasePen):
    def __init__(s,gs): super().__init__(gs); s.rings=[]; s.cur=[]
    def _moveTo(s,p): s.cur=[p]
    def _lineTo(s,p): s.cur.append(p)
    def _curveToOne(s,a,b,c):
        p0=s._getCurrentPoint()
        for i in range(1,13):
            t=i/12; mt=1-t
            s.cur.append((mt**3*p0[0]+3*mt*mt*t*a[0]+3*mt*t*t*b[0]+t**3*c[0], mt**3*p0[1]+3*mt*mt*t*a[1]+3*mt*t*t*b[1]+t**3*c[1]))
    def _qCurveToOne(s,a,b):
        p0=s._getCurrentPoint()
        for i in range(1,13):
            t=i/12; mt=1-t
            s.cur.append((mt*mt*p0[0]+2*mt*t*a[0]+t*t*b[0], mt*mt*p0[1]+2*mt*t*a[1]+t*t*b[1]))
    def _closePath(s):
        if len(s.cur)>2: s.rings.append(s.cur)
        s.cur=[]
    _endPath=_closePath

def forma_noto(gs, nombre):
    pen=Plana(gs); gs[nombre].draw(pen)
    g=Polygon()
    for r in pen.rings: g=g.symmetric_difference(Polygon(r).buffer(0))
    return g

def a_pluma(geom, pen):
    for g in getattr(geom,'geoms',[geom]):
        if g.geom_type!='Polygon' or g.is_empty: continue
        g=orient(g,sign=-1.0)
        for ring in [g.exterior,*g.interiors]:
            pts=[(round(x),round(y)) for x,y in list(ring.coords)[:-1]]
            pen.moveTo(pts[0])
            for q in pts[1:]: pen.lineTo(q)
            pen.closePath()

def contornos(gs, nombre):
    rp=DecomposingRecordingPen(gs); gs[nombre].draw(rp)
    cs=[];cur=[]
    for op,args in rp.value:
        cur.append((op,args))
        if op in('closePath','endPath'): cs.append(cur);cur=[]
    return cs
def caja(c):
    bp=BoundsPen(None)
    for op,args in c: getattr(bp,op)(*args)
    return bp.bounds

def crear(mapa, salida, nombre, punto_o=True):
    f=TTFont(ORIGEN_JULIUS); cm=f.getBestCmap(); gs=f.getGlyphSet()
    n=TTFont(ORIGEN_TIFINAGH); ncm=n.getBestCmap(); ngs=n.getGlyphSet()
    # grosor del trazo de Noto: ancho de ⵏ (yan)
    bp=BoundsPen(ngs); ngs[ncm[0x2D4F]].draw(bp); nx0,ny0,nx1,ny1=bp.bounds
    n_stem=nx1-nx0; n_alto=ny1-ny0
    nuevos={}; avances={}
    for lat,tif in mapa.items():
        forma0=forma_noto(ngs,ncm[ord(tif)])
        for base in (lat, lat.lower()):
            gb=cm[ord(base)]
            bb=[caja(c) for c in contornos(gs,gb)]
            y1=max(b[3] for b in bb); y0=min(b[1] for b in bb if b[1]<50) if any(b[1]<50 for b in bb) else 0
            alto=y1 if lat!='O' else y1  # altura de mayúscula o versalita
            alto_ref = 715 if base.isupper() else 715*0.0+ (gs[cm[ord('i')]] and caja(contornos(gs,cm[ord('i')])[0])[3])
            s=alto_ref/n_alto
            from shapely import affinity
            g=affinity.scale(forma0,s,s,origin=(0,0))
            # adelgazar al grosor de Julius
            delta=(n_stem*s-STEM*(alto_ref/715))/2
            if delta>0: g=g.buffer(-delta,join_style=2,mitre_limit=4)
            gx0,gy0,gx1,gy1=g.bounds
            lsb=f['hmtx'][gb][1]; rsb=f['hmtx'][gb][0]-max(b[2] for b in bb)
            g=affinity.translate(g, lsb-gx0, -gy0)
            adv=round((gx1-gx0)+lsb+max(rsb,lsb))
            for ch in [c for c in map(chr,range(0x20,0x250)) if unicodedata.normalize('NFD',c)[0]==base]:
                if ord(ch) not in cm: continue
                gn=cm[ord(ch)]
                acentos=[c for c in contornos(gs,gn) if caja(c)[1]>alto_ref-5 or caja(c)[3]<-5]
                pen=TTGlyphPen(None); a_pluma(g,pen)
                if acentos:
                    # centra el acento sobre la letra nueva
                    ax=(min(caja(c)[0] for c in acentos)+max(caja(c)[2] for c in acentos))/2
                    dx=round(adv/2-ax)
                    for c in acentos:
                        for op,args in c: getattr(pen,op)(*[(round(a[0]+dx),round(a[1])) if a is not None else None for a in args])
                nuevos[gn]=pen.glyph(); avances[gn]=adv
    for gn,g in nuevos.items():
        f['glyf'][gn]=g; g.recalcBounds(f['glyf']); f['hmtx'][gn]=(avances[gn], g.xMin if hasattr(g,'xMin') else 0)
    for r in f['name'].names:
        if r.nameID in (1,3,4,6,16): r.string = nombre.replace(' ','') if r.nameID==6 else nombre
    f.flavor='woff2'; f.save(salida)

MAPA={'A':'ⴷ','C':'ⵎ','E':'ⵟ','H':'ⴼ','I':'ⵊ','K':'ⴽ','O':'ⵙ','Q':'ⵕ','U':'ⵡ','X':'ⵅ'}
crear(MAPA, sys.argv[3], 'Latin Tifinagh')
print('ok')
