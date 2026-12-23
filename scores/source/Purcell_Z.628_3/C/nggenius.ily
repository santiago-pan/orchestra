\version "2.16.0"
\language "english"

%**************Act III "What power art thou?"
\relative c {
  \override TextSpanner #'style = #'trill
  \override TextSpanner #'(bound-details right padding) = #-1.2
  R1*7
  R1% ^\GGEN
%% 37
  r4 c8[^\markup { \right-align \GGEN } c] c[\TO c c]\TN c
  d8[\TO d d]\TN d d[\TO d d]\TN d |
  ef8[\TO ef ef]\TN ef e8[\TO e e]\TN e
%% 40
  f8[\TO f f]\TN f fs fs fs fs
  g8[\melisma g] g4\melismaEnd r a8[ a]
  bf8[\TO bf bf]\TN bf b[\TO b b]\TN b |
  c8[\TO \melisma c c c] c[ c c]\TN \melismaEnd b
  c8[ \melisma c] c4 \melismaEnd r2 |
  R1
  r2 c8[\TO c c]\TN c
  c8[\TO bf bf]\TN bf bf[\TO bf bf]\TN bf |
  bf8[ a a] a af[\TO af af]\TN af
  g8[\TO g g]\TN c c[ f, f] f |
%% 50
  e8[\TO e e]\TN e f[\TO f f]\TN b,
  c8[ c c] c f[\TO f f f]\TN |
  R1
  r4 f8 f f[\TO f f]\TN f
  g8[\TO g g]\TN g a[\TO a a]\TN a |
  bf8[\TO bf bf]\TN bf b[\TO b b]\TN b
  c8[\TO c c]\TN c d[\TO d d]\TN d |
  ef[\TO ef ef \TN ef] r4 ef8 d
  d8 d d c df[\TO df df]\TN df |
  b8[\TO b b b]\TN r4 c8 c
%% 60
  c8 bf! bf[\TO bf bf]\TN af af af |
  af4( g) g8 g g f
  f8[ ef ef] ef d4. c8 |
  c2 r
  r4 r \clef "treble"
}

