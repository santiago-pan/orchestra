import unittest
from scores import morning
from src.score import performance


class MorningTests(unittest.TestCase):
    def setUp(self):
        self.lines = morning.score()
        self.parts = performance(morning.midi(self.lines))

    def test_orchestral_excerpt(self):
        self.assertNotIn('Piano', self.parts)
        self.assertEqual(len(self.parts), 10)
        self.assertEqual(len(morning.CLOCK), 24*6+1)
        self.assertEqual([n.pitch for n in self.parts['Flute'][:6]], [83,80,78,76,78,80])
        self.assertEqual([n.pitch for n in self.parts['Oboe'][:6]], [71,68,66,64,66,68])
        self.assertAlmostEqual(self.parts['Oboe'][0].start, 9.91, places=3)
        self.assertAlmostEqual(self.parts['Double bass'][0].start, 50.20, places=3)

    def test_phrases_close_in_the_key_of_the_orchestra(self):
        # The last bar of each phrase, as heard in the Musopen recording.
        closes = {('Flute',4):[83,80,78,76], ('Oboe',8):[75,72,70,68], ('Flute',12):[87,84,82,80], ('Oboe',16):[78,75,73,71],
                  ('Violins',24):[85,81,80,78], ('Violas',24):[73,69,68,66], ('Cellos',24):[61,57,56,54]}
        for (name,bar),pitches in closes.items():
            a,b = morning.CLOCK[(bar-1)*6], morning.CLOCK[bar*6]
            tunes = [[n.pitch for n in line if a-1e-6 <= n.start < b-1e-6] for line in self.lines[name]]
            self.assertIn(pitches, tunes, (name,bar))
            # The other parts hold the note it comes to rest on.
            rest = (morning.CLOCK[(bar-1)*6+3]+morning.CLOCK[(bar-1)*6+4])/2
            under = {n.pitch%12 for desk,lines in self.lines.items() if desk not in (name,'Timpani')
                     for line in lines for n in line if n.start <= rest < n.end}
            self.assertIn(pitches[-1]%12, under, (name,bar))

    def test_timing_and_independent_lines(self):
        key = lambda n: (n.pitch, n.start)
        for name, lines in self.lines.items():
            for line in lines:
                for a, b in zip(line, line[1:]):
                    self.assertLessEqual(a.end, b.start + 1e-6, name)
            expected = sorted((n for line in lines for n in line), key=key)
            actual = sorted(self.parts[name], key=key)
            self.assertEqual(len(actual), len(expected))
            for a, b in zip(actual, expected):
                self.assertEqual((a.pitch, a.velocity), (b.pitch, b.velocity))
                self.assertAlmostEqual(a.start, b.start, delta=.001)
                self.assertAlmostEqual(a.end, b.end, delta=.001)
                self.assertLessEqual(b.end, morning.DURATION)
