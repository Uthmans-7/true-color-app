# Test 3: White backgrounds and photos that were already fine

- **Date:** 31 December 2026
- **Photos:** 300 clothes photos that Test 1 did not use
- **Limits:** the light is simulated, and the white backgrounds were added on a computer

## The bug

The app ignored very bright pixels when it estimated the light. On a white background, only
the item was left. The app took the item's own color for a tint and removed it: a red shirt
on white turned gray.

## The fix

The app now estimates the light twice, with and without the item, and uses the smaller
correction. Bright pixels count.

## Results

Average color error (Delta E 2000). Lower is better.

| Light | Scene | Photo as taken | Before | After |
|---|---|---|---|---|
| Good | White background | 1.3 | 2.8 | **1.3** |
| Good | Own background | 1.3 | 5.2 | 4.6 |
| Good | Close-up | 0.8 | 3.1 | 2.8 |
| Bad | White background | 9.6 | 5.2 | 5.4 |
| Bad | Own background | 9.4 | 6.4 | 6.1 |
| Bad | Close-up | 9.2 | 8.2 | 7.9 |

Photos made clearly worse (error up by more than 5):

| Light | Scene | Before | After |
|---|---|---|---|
| Good | White background | 7.7% | **0%** |
| Good | Own background | 27.7% | 22.7% |
| Good | Close-up | 16.7% | 13.7% |
| Bad | White background | 1.4% | 0% |
| Bad | Own background | 6.8% | 5.3% |
| Bad | Close-up | 4.9% | 3.5% |

## What is still wrong

**In good light, the app still clearly changes about 23% of photos that have a colored
background,** such as a wooden floor. It cannot tell a brown floor from yellow light. Some of
these photos may have had a real tint, so the true share may be lower.

Test 1 did not show this, because its 46 photos were easier.

## Run it

```bash
python -m experiments.test_3_white_background.run
```
