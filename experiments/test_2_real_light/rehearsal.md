# Test 2, computer rehearsal

**Date:** 29 December 2026
**Status:** simulation done. The test with a real person is still to do.

## Result in short

- The weak spot is real in simulation: **picking under a yellow bulb can throw away the
  automatic fix.** The person matches the yellow look of the item, not its true color.
- Tinting the 6 versions like white paper under the same bulb helps a lot.
- **Even then, not picking at all was better under a yellow bulb.** The automatic fix alone
  had the lowest error unless the person fully sees through the light.

## Numbers

Average color error (Delta E 2000) for 46 clothing items. Lower is better.

"Eyes cancel the light" is how much of the bulb's color the person's eyes remove when
judging the real item. Nobody has measured it for this app, so four levels were tried.

| Eyes cancel the light | Photo as taken | Auto-fix, no picking | Pick, plain screen | Pick, screen matched to room | Best of the 6 |
|---|---|---|---|---|---|
| 0% | 10.9 | 4.1 | 10.2 | 6.3 | 3.6 |
| 50% | 10.9 | 4.1 | 9.5 | 5.7 | 3.6 |
| 80% | 10.9 | 4.1 | 6.6 | 5.4 | 3.6 |
| 100% | 10.9 | 4.1 | 4.4 | 5.1 | 3.6 |

## Why Test 1 looked better

Test 1 gave its simulated person the true color. That is the 100% row here. In a real
yellow-lit room it may be much lower.

## Limits

- The bulb, the photos and the person are all simulated.
- The plain, neutral backgrounds in these photos help the automatic fix.
- The 6 versions are not the same as in Test 1, because DeepWB is left out.
- Pick noise (2) and paper-matching error (10%) are assumptions.

## What the real test must answer

1. How far apart are the bulb pick and the window pick for a real person?
2. Does matching the screen to the room bring them closer?
3. Does the automatic fix alone beat both picks made under the bulb?
