"""Turn a map of the countries into src/land.js: which dots of a grid are on land.

The map is Natural Earth's 1:10m countries (public domain, https://www.naturalearthdata.com), as GeoJSON:
https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_10m_admin_0_countries.geojson
Only needed to make land.js again: python -m src.land path/to/ne_10m_admin_0_countries.geojson
"""
import json
import sys
import numpy as np
from .score import ROOT

# Dots per degree of longitude. The rows are as far apart on a Mercator map, from NORTH down to SOUTH.
FINE,NORTH,SOUTH = 2,75,-56

def mercator(lat):
    return np.degrees(np.arcsinh(np.tan(np.radians(lat))))

def edges(countries):
    """Every side of every outline. Borders appear twice, once for each neighbour, and cancel out."""
    a,b = [],[]
    for f in countries['features']:
        g = f['geometry']
        for polygon in [g['coordinates']] if g['type']=='Polygon' else g['coordinates']:
            for ring in polygon:
                line = np.array([p[:2] for p in ring],dtype=float)
                a.append(line[:-1])
                b.append(line[1:])
    return np.concatenate(a),np.concatenate(b)

def rows(countries):
    """For every row of dots from north to south the lengths of sea, land, sea, land..."""
    a,b = edges(countries)
    top,bottom = mercator(NORTH),mercator(SOUTH)
    out = []
    for i in range(int((top-bottom)*FINE)):
        lat = np.degrees(np.arctan(np.sinh(np.radians(top-(i+.5)/FINE))))
        hit = (a[:,1]>lat)!=(b[:,1]>lat)
        p,q = a[hit],b[hit]
        shores = np.sort(p[:,0]+(lat-p[:,1])/(q[:,1]-p[:,1])*(q[:,0]-p[:,0]))
        dots = -180+(np.arange(360*FINE)+.5)/FINE
        land = np.searchsorted(shores,dots)%2
        turns = np.flatnonzero(np.diff(np.concatenate([[0],land,[0]])))
        # A row without land is a single 0.
        out.append(np.diff(np.concatenate([[0],turns])).tolist() or [0])
    return out

if __name__=='__main__':
    runs = rows(json.load(open(sys.argv[1])))
    text = ';'.join(','.join(np.base_repr(n,36).lower() for n in r) for r in runs)
    (ROOT/'src/land.js').write_text(f'''// Which dots of a grid are on land, made by src/land.py from Natural Earth's map of the world, which is in the public domain.
// {FINE} dots to a degree of longitude, on a Mercator map from {NORTH} degrees north. Every row counts sea, land, sea, land... in base 36.
const LAND={{fine:{FINE},north:{NORTH},rows:'{text}'}};
''')
    print(len(runs),'rows',round(len(text)/1000),'kB')
