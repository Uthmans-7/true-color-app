# True Color App

Photos of clothes often show the wrong color. This project makes the photo closer to the
real item before you share it.

**The idea:** the person taking the photo has the real item in front of them. The app shows
6 versions of the photo, and they tap the one that matches best.

**Status:** research stage. There is no app yet.

## Version 1

Take a photo → automatic fix → 6 versions → tap the closest → share.
A "wrong shirt?" button covers photos where another item is in the middle.

## What we know so far

| Test | Question | Result |
|---|---|---|
| [Test 1](experiments/test_1_clothes/report.md) | Which fix works on clothes? | No single fix is reliable. Picking from 6 mixed versions cut the color error from 10.0 to 4.8 (simulated light and picks) |
| Test 2 | Do people pick the same version under a yellow bulb and near a window? | [Rehearsal](experiments/test_2_real_light/rehearsal.md) says no: picking under a bulb can undo the automatic fix. The [real test](experiments/test_2_real_light/plan.md) is next |

## Folders

- `docs/`: the discussion, decisions and first R&D report
- `truecolor/`: shared color code
- `experiments/`: one folder per test, with its code and report
- `scripts/`: downloads the research code and photos

## Run Test 1

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
./scripts/fetch_third_party.sh
python -m experiments.test_1_clothes.run
```

The download is several hundred MB. Results are saved to `results/test_1.csv`.

## Licenses

The research code and photos are downloaded, not stored here.

- WB_sRGB and Deep White-Balance Editing: CC BY-NC-SA 4.0, **non-commercial only**
- WB color augmenter: MIT
- Clothes photos: CC0

If this project ever earns money, the non-commercial parts must be replaced or licensed.
