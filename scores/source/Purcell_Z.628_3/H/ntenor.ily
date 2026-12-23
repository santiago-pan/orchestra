\version "2.16.0"
\language "english"

% CHORUS "see we assemble"
%MTenor
\relative c' {
  \override TextSpanner #'style = #'trill
  \override TextSpanner #'(bound-details right padding) = #-1
  c8[\TO c c]\TN c b[\TO b b]\TN b  |
  c8[ c] c c d[ d] d d  |
  b8[ b] b b c[\melisma c] c4\melismaEnd  |
%% 180
  r2 r4 r8 g  |
  b8[\TO b b]\TN b c[ c] c c  |
  c8[ c] c c bf[ bf] bf bf  |
  bf8[\melisma bf] bf4\melismaEnd r r8 c  |
  c8[\TO c]\TN c c c[\TO c c]\TN c  |
  d8[\TO d]\TN d d ef[\TO ef ef]\TN ef  |
  d8 d d d c c r c  |
  d8 d d d c c r c  |
  b8 b b b c[ c] c c  |
  b8[\TO b b]\TN b r2  |
%% 190
  r4 r8 b c[ c] c c  |
  c8[ c] c c d[ d] d d  |
  bf8[\TO bf bf]\TN bf bf[ bf] bf bf  |
  c8[\TO c c]\TN c a[ a] a bf16[ a]  | %% original c8[ c c] c a[ g] a bf16[ g]
  g8[\TO g g]\TN g g g g g  |
  g8 g r g a a b b  |
  c8[ c] c c b[ b] b b  |
  c8[ c] r c c[ c] c c  |
  bf8[ bf] bf bf bf[ bf] bf bf  |
  af!8[ af] af af g[ g] g g  |
%% 200
  g8[\melisma g g g] g4\melismaEnd r  |
  R1*13
  R1*3/4
}

