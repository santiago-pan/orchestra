\version "2.16.0"
\language "english"

%% CHORUS "See we assemble"
%MSoprano
\relative c'' {
  \override TextSpanner #'style = #'trill
  \override TextSpanner #'(bound-details right padding) = #-1
  ef8[\TO ef ef]\TN ef d[\TO d d]\TN g  |
  ef8[ ef] ef ef f[ f] f f  |
  d8[ d] d d ef[\melisma ef] ef4\melismaEnd  |
%% 180
  r2 r4 r8 ef  |
  d8[\TO d d]\TN g ef[ ef] ef ef  |
  f8[ f] f f d[ d] d d  |
  g8[\melisma g] g4\melismaEnd r r8 g,  |
  af8[\TO af]\TN af af a[\TO a a]\TN a  |
  bf8[\TO bf]\TN bf bf b[\TO b b]\TN b  |
  b8 b b b c c r c  |
  b8 b b b c c r c  |
  d8 d d d ef[ ef] ef ef  |
  d8[\TO d d]\TN d r2  |
%% 190
  r4 r8 g ef[ ef] ef ef  |
  f8[ f] f f d[ d] d d  |
  ef8[\TO ef ef]\TN df df[ df] df df  |
  c8[\TO c c]\TN c c[ c] c c  |
  b8[\TO b b]\TN b b b b b  |
  c8 c r c d d d d  |
  ef8[ ef] ef ef d[ d] d g  |
  ef8[ ef] r ef f[ f] f f  |
  d8[ d] d d ef[ ef] ef ef  |
  c8[ c] c c c[ c] c b  |
%% 200
  c8[\melisma c c c] c4\melismaEnd r4  |
  R1*13
  R1*3/4
}

