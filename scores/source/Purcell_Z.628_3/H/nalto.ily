\version "2.16.0"
\language "english"

% CHORUS "See we assemble"
\relative c'' {
  \override TextSpanner #'style = #'trill
  \override TextSpanner #'(bound-details right padding) = #-1
  g8[\TO g g]\TN g g[\TO g g]\TN g
  g8[ g] g g af![ af] af af
  g8[ g] g g g[\melisma g] g4\melismaEnd |
%% 180
  r2 r4 r8 g
  g8[\TO g g]\TN g g[ g] g g
  af8[ af] af af f[ f] f f
  ef8[\melisma ef] ef4\melismaEnd r r8 e
  f8[\TO f]\TN f f f[\TO f f]\TN f |
  fs8[\TO fs]\TN fs fs g[\TO g g]\TN g
  g8 g g g g g r g
  g8 g g g g g r g
  f8 f f f g[ g] g g
  g[\TO g g]\TN g r2 |
%% 190
  r4 r8 g g[ g] g g
  af8[ af] af af f[ f] f f
  g8[\TO g g]\TN ef ef[ ef] ef ef
  ef8[\TO ef ef]\TN ef ef[ d] d d
  d[\TO d d]\TN d d d d d |
  ef8 ef r ef f f f f
  g8[ g] g g g[ g] g g
  g8[ g] r g af[ af] af af
  f8[ f] f f g[ g] g g
  ef8[ ef] ef f d[ d] d d
  ef8[\melisma ef ef ef] ef4\melismaEnd r |
  R1*13
  R1*3/4
}

