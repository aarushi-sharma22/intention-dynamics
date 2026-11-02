# D-246, the hemisphere control with lapses and each hemisphere's noise calibrated

Built by `scripts/bio/toy_hemispheres_d246.py` at 0b18671. Nothing here is a result about mice except the real column, which is D-243's record. Both kinds of twin keep D-245's R knobs, and the two stores D-245's pull, 3.61 per second, which gives the pair the mice's lifetime. Each is calibrated to two real rates: each hemisphere's crossing rate, 29.6% on the left and 31.4% on the right, by a multiplier on that hemisphere's cells' R knob, and the wrong licks on trials where neither crossed, 7.0%, by lapses, trials whose lick goes to the wrong side whatever the store holds. One store: the read's information on the left 0.614 and on the right 0.547 of D-245's, and lapses on 2.2% of trials, the no-crossing error rate without them 4.8%. Two stores: the read's information on the left 0.531 and on the right 0.447 of D-245's, and lapses on 4.6% of trials, the no-crossing error rate without them 2.5%. The rows below are from the final run with both settings, its crossing and no-crossing rates as reached. Intervals are 95% over 1,000 resamples of sessions for the real data and of twins for the twins.

| quantity | real, D-243 | one store | two stores |
|---|---|---|---|
| trials licked to the wrong side | 17.2% (15.2 to 19.2) | 16.9% (13.4 to 20.6) | 10.9% (8.1 to 14.1) |
| left ALM crossed | 29.6% (27.1 to 32.4) | 30.1% (26.5 to 33.5) | 29.8% (26.5 to 33.1) |
| right ALM crossed | 31.4% (28.6 to 34.0) | 31.4% (28.1 to 34.4) | 32.2% (29.0 to 34.9) |
| the two disagree, one crossed | 34.4% (31.4 to 37.1) | 37.3% (34.1 to 40.3) | 40.1% (37.1 to 42.7) |
| both crossed | 13.3% (11.8 to 15.0) | 12.1% (10.0 to 14.0) | 10.9% (9.1 to 12.9) |
| one crossed: the lick follows the one that crossed | 20.6% (18.2 to 22.7) | 19.8% (15.7 to 24.3) | 11.9% (8.4 to 15.6) |
| both crossed: the lick goes to the side they crossed to | 48.9% (44.8 to 53.5) | 49.2% (42.9 to 55.3) | 23.8% (16.4 to 30.9) |
| neither crossed: the lick goes to the wrong side | 7.0% (5.5 to 8.4) | 7.0% (5.5 to 8.7) | 7.2% (6.0 to 8.9) |

The reading fixed before the run, as D-246 gives it: a kind matches a rate when the real rate lies inside its 95% interval. One store matches the one-crossed rate: yes, the both-crossed rate: yes. Two stores: no and no. So the one-store twins match both rates and are the picture.
