\version "2.16.0"
\language "english"

% CHORUS "See we assemble"
\relative c {
  \override TextSpanner #'style = #'trill
  \override TextSpanner #'(bound-details right padding) = #-1
  c8[\TO c c]\TN c g'[\TO g g]\TN g  |
  c8[ c] c c f,[ f] f f  |
  g8[ g] g g c,[\melisma c] c4\melismaEnd  |
%% 180
  r2 r4 r8 c  |
  g'8[\TO g g]\TN g c[ c] c c  |
  f,8[ f] f f bf[ bf] bf bf  |
  ef,8[\melisma ef] ef4\melismaEnd r r8 c  |
  f8[\TO f]\TN f f ef[\TO ef ef]\TN ef  |
  d8[\TO d]\TN d d g[\TO g g]\TN g  |
  f8 f f f ef ef r ef  |
  f8 f f f ef ef r ef  |
  d8 d d d c[ c] c c  |
  g'8[\TO g g]\TN g r2  |
%% 190
  r4 r8 g c[ c] c c  |
  f,8[ f] f f bf[ bf] bf bf  |
  g8[\TO g g]\TN g g[ g] g g  |
  af8[\TO af af]\TN af fs[ fs] fs fs  |
  g8[\TO g g]\TN g f f f f  |
  ef8 ef r ef d d d d  |
  c8[ c] c c g'[ g] g g  |
  c8[ c] r c f,[ f] f f  |
  bf8[ bf] bf bf ef,[ ef] ef ef  |
  af!8[ af] af f g[ g] g g  |
%% 200
  c,8[\melisma c c c] c4\melismaEnd r  |
  R1*13
  R1*3/4
}

