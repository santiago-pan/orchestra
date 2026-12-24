"""The map: its land is where land is, and every hall stands on it."""
import json
import re
import unittest
import numpy as np
from src.halls import HOUSES, USUAL
from src.land import FINE, NORTH, mercator, rows
from src.score import ROOT

TEXT = (ROOT/'src/land.js').read_text()
ROWS = [[int(n,36) for n in r.split(',')] for r in re.search(r"rows:'([^']+)'",TEXT)[1].split(';')]

def land(lat, lon):
    row = ROWS[int((mercator(NORTH)-mercator(lat))*FINE)]
    return bool(np.searchsorted(np.cumsum(row),(lon+180)*FINE,side='right')%2)

class MapTests(unittest.TestCase):
    def test_land_and_sea(self):
        for name,lat,lon in (('Madrid',40.4,-3.7),('Berlin',52.5,13.4),('Nairobi',-1.3,36.8),('Denver',39.7,-105),('Alice Springs',-23.7,133.9),('Kyoto',35,135.8)):
            self.assertTrue(land(lat,lon),name)
        for name,lat,lon in (('Atlantic',45,-30),('Mediterranean',38,6),('Black Sea',43.3,34),('Tasman Sea',-38,160),('Hudson Bay',60,-86)):
            self.assertFalse(land(lat,lon),name)

    def test_no_row_is_wider_than_the_world(self):
        for r in ROWS:
            self.assertLessEqual(sum(r),360*FINE)
            self.assertTrue(all(n>0 for n in r[1:]))

    def test_every_real_hall_is_on_land_and_described(self):
        for name,house in HOUSES.items():
            self.assertTrue(house.size and house.story and (ROOT/'src/pictures'/(name+'.jpg')).exists(),name)
            if name!=USUAL:
                self.assertTrue(house.built and house.holds and house.city,name)
                lat,lon = house.at
                # A dot is half a degree wide, and a city by the sea may fall beside its own.
                self.assertTrue(any(land(lat+a,lon+b) for a in (-.4,0,.4) for b in (-.5,0,.5)),name)

    def test_a_lake_and_a_border_are_read_from_the_outline(self):
        def ring(a,b,c,d):
            return [[a,c],[b,c],[b,d],[a,d],[a,c]]
        # Two countries that share a border at 10 degrees east, the second with a hole in it
        world = {'features':[{'geometry':{'type':'Polygon','coordinates':[ring(0,10,0,20)]}},
                             {'geometry':{'type':'MultiPolygon','coordinates':[[ring(10,30,0,20),ring(15,20,5,15)]]}}]}
        out = rows(world)
        def at(lat):
            return out[int((mercator(NORTH)-mercator(lat))*FINE)]
        self.assertEqual(at(18),[180*FINE,30*FINE])
        self.assertEqual(at(10),[180*FINE,15*FINE,5*FINE,10*FINE])
        self.assertEqual(at(40),[0])

if __name__=='__main__':
    unittest.main()
