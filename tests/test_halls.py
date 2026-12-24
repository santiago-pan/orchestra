"""The halls: each sounds as long as the real one, and the usual one is untouched by a visit to another."""
import unittest
import numpy as np
from scipy import signal
from src import hall, places
from src.audio import RATE
from src.halls import HOUSES, USUAL
from src.score import Note

def seconds(x, hz):
    """How long the echo lasts in one octave."""
    y = signal.sosfiltfilt(signal.butter(3,[hz/2**.5,hz*2**.5],'band',fs=RATE,output='sos'),x,axis=0)
    left = np.cumsum(np.sum(y**2,axis=1)[::-1])[::-1]
    db = 10*np.log10(left/left[0]+1e-15)
    a,b = np.argmax(db<-8),np.argmax(db<-35)
    return -60/np.polyfit(np.arange(a,b)/RATE,db[a:b],1)[0]

class HallsTests(unittest.TestCase):
    def tearDown(self):
        hall.enter()

    def test_the_echo_lasts_as_long_as_in_the_real_hall(self):
        for name,house in HOUSES.items():
            if house.decay:
                hall.enter(name)
                x = hall.tail()
                self.assertTrue(np.isfinite(x).all())
                for hz,wanted in zip(hall.OCTAVES,house.decay):
                    with self.subTest(name,hz=hz):
                        self.assertLess(abs(seconds(x,hz)/wanted-1),.05)

    def test_leaving_a_hall_leaves_nothing_behind(self):
        at = (-.6,7.7)
        def now():
            return hall.response(*at)[0].copy(),places.heard_from('balcony',False,(at,),hall.HOUSE)[0].copy(),hall.LISTENER,hall.REACH
        before = now()
        hall.enter('vienna')
        there = now()
        hall.enter()
        after = now()
        for a,b,c in zip(before,there,after):
            np.testing.assert_array_equal(a,c)
        self.assertGreater(np.abs(before[0]-there[0]).max(),.001)
        self.assertGreater(np.abs(before[1]-there[1]).max(),.0001)

    def test_everyone_is_inside(self):
        for name,house in HOUSES.items():
            w = house.walls
            hall.enter(name)
            ears = [house.listener]+[places.place(p,small)[0] for p in places.PLACES for small in (False,True)]
            players = [(s.x,s.y,1.1) for s in hall.seating() if s.y<=(house.depth or 99)]
            for x,y,z in ears+players:
                self.assertTrue(w['left']+1<x<w['right']-1 and w['far']+1<y<w['back'] and z<w['ceiling'],(name,x,y,z))

    def test_nobody_shares_a_chair(self):
        for name,house in HOUSES.items():
            hall.enter(name)
            chairs = [(s.x,s.y) for s in hall.seating() if s.y<=(house.depth or 99)]
            for i,a in enumerate(chairs):
                for b in chairs[:i]:
                    self.assertGreater(np.hypot(a[0]-b[0],a[1]-b[1]),.6,(name,a,b))

    def test_a_large_orchestra_fits_in_amsterdam_and_berlin(self):
        parts = {d:[Note(0,1,60,60)] for d in ('Violins','Violins II','Violas','Cellos','Double bass','Timpani','Harp','Tuba','Bass drum','Cymbals')}
        for name in ('amsterdam','berlin'):
            hall.enter(name)
            self.assertEqual(hall.stage(parts,[])['house'],name)

    def test_a_stage_that_is_too_shallow_says_so(self):
        hall.enter('vienna')
        with self.assertRaisesRegex(ValueError,'Vienna.*Bass drum'):
            hall.stage({'Violins':[Note(0,1,70,60)],'Bass drum':[Note(0,1,36,60)]},[])
        # The timpani come forward and fit.
        self.assertEqual(hall.stage({'Violins':[Note(0,1,70,60)],'Timpani':[Note(0,1,45,60)]},[])['house'],'vienna')
        hall.enter()
        self.assertNotIn('house',hall.stage({'Violins':[Note(0,1,70,60)]},[]))

if __name__=='__main__':
    unittest.main()
