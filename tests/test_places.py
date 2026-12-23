"""The other seats in the hall: direction, distance and reverberation, and the recordings made there."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest import mock
import numpy as np
from src import hall, places
from src.audio import RATE

def measure(name, desk, small=False):
    """Level, right against left, and direct sound against the hall, in dB."""
    out = []
    for voice in hall.voices(desk):
        chairs = tuple((s.x,s.y) for s in hall.seating() if (s.desk,s.voice)==(desk,voice))
        impulse,direct,_ = places.heard_from(name,small,chairs)
        own,room = np.array([a**2 for a,_ in direct]),np.sum(impulse.astype('d')**2,axis=0)
        out.append([(own+room).mean(),(own+room)[1]/(own+room)[0],own.sum()/room.sum()])
    return 10*np.log10(np.mean(out,axis=0))

BEST = places.Place('Best',hall.LISTENER,(0,5),hall.LISTENER,(0,5),1.)

def change(name, desk):
    """How much louder a desk is here than in the best seat, in dB."""
    with mock.patch.dict(places.PLACES,{'best':BEST}):
        return measure(name,desk)[0]-measure('best',desk)[0]

class PlacesTests(unittest.TestCase):
    def test_the_model_agrees_with_the_best_seat(self):
        noise = np.random.default_rng(4).normal(size=RATE).astype('f')
        with mock.patch.dict(places.PLACES,{'best':BEST}):
            for x,y in ((0,3),(-.6,7.7),(1.7,8.9)):
                a,b = places.hear(noise,None,'best',False,((x,y),)),hall.seat_sound(noise,x,y)
                self.assertLess(np.abs(a-b).max(),.06*np.abs(b).max())

    def test_left_and_right_follow_the_way_you_face(self):
        for name in ('podium','front'):
            self.assertLess(measure(name,'Violins')[1],-2)
            self.assertGreater(measure(name,'Cellos')[1],2)
        # Among the players you look at the conductor, so the first violins are on your right.
        self.assertGreater(measure('inside','Violins')[1],2)
        self.assertLess(measure('inside','Cellos')[1],-2)

    def test_close_seats_are_direct_and_the_balcony_is_all_hall(self):
        for desk in ('Violins','Violas','Flute','Horn'):
            podium,balcony = measure('podium',desk),measure('balcony',desk)
            self.assertGreater(podium[0],balcony[0]+3)
            self.assertGreater(podium[2],balcony[2]+5)
        self.assertGreater(change('inside','Flute'),change('inside','Violins')+4)
        # The strings cover the winds in the front row.
        self.assertGreater(change('front','Violins'),change('front','Clarinet')+2)

    def test_makes_a_recording_for_every_seat(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            store,rng = places.Dry(out/'dry'),np.random.default_rng(2)
            mix = 0
            for desk,at in (('Flute',(-.6,7.7)),('Oboe',(.6,7.7))):
                mono = (.02*rng.normal(size=2*RATE)).astype('f')
                store.keep(desk,0,mono,None,[at],-3.)
                mix = mix+hall.seat_sound(mono,*at)*10**(-3/20)
            curve = np.linspace(1,.5,2*RATE)[:,None]
            report = places.publish(out,store,mix*2,2.,{'Flute':curve},'Test','Nobody')
            self.assertFalse((out/'dry').exists())
            self.assertEqual({p.stem for p in (out/'seats').iterdir()},set(places.PLACES))
            self.assertGreater(report['inside'][0],report['balcony'][0]+5)

if __name__=='__main__':
    unittest.main()
