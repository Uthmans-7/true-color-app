# True Color App

Photos of clothes often show the wrong color. This project makes the photo closer to the
real item before you share it.

**The idea:** the person taking the photo has the real item in front of them. The app shows
6 versions of the photo, and they tap the one that matches best.

**Status:** first working version, on the branch `version-1`. Not yet tested by real users.
Public copy of the app: https://uthmans-7.github.io/true-color-app/

## Version 1

1. Take a photo or choose one
2. The app fixes the color by itself
3. Drag to compare before and after
4. **Not right?** opens 6 versions, and you tap the one closest to the real item
5. **Wrong item?** lets you tap your item if another one is in the middle
6. Share or save the photo
7. Friends can say with one tap if the color is closer, the same or worse

Picking is optional because the [Test 2 rehearsal](experiments/test_2_real_light/rehearsal.md)
showed that picking under yellow light can undo the automatic fix. The real Test 2 may
change this.

If the item fills the whole photo, the app keeps the original color and says why. On the
Test 1 photos this check caught about 70% of close-ups, with about 10% false alarms.

### Run it

The app is plain HTML and JavaScript. Photos are processed in the browser and never uploaded.
Answers are saved only in the Vercel version, because they need the small function in `app/api/`.

```bash
python -m http.server 8000 --directory app
```

Then open http://localhost:8000.

### What the Vercel version saves

Phone model, browser, screen size, time, the version picked, the opinion, and the screen mode
(Vivid, Natural or not sure). It does not save photos, names, phone numbers or IP addresses.
The function `app/api/event.mjs` writes to a Postgres database (Neon) with a role that can add
rows but not read them. It needs one setting: `DATABASE_URL`.

### Check the color math

```bash
pip install pytest
python -m pytest tests
```

This needs Node. It checks that the app and the Python code give the same colors.

## What we know so far

| Test | Question | Result |
|---|---|---|
| [Test 1](experiments/test_1_clothes/report.md) | Which fix works on clothes? | No single fix is reliable. Picking from 6 mixed versions cut the color error from 10.0 to 4.8 (simulated light and picks) |
| Test 2 | Do people pick the same version under a yellow bulb and near a window? | [Rehearsal](experiments/test_2_real_light/rehearsal.md) says no: picking under a bulb can undo the automatic fix. The [real test](experiments/test_2_real_light/plan.md) is next |
| [Test 3](experiments/test_3_white_background/report.md) | Does the app keep good colors? | On white backgrounds, yes, after a bug fix. On colored backgrounds it still clearly changes about 23% of good photos |

## Folders

- `app/`: version 1 of the app
- `docs/`: the discussion, decisions and first R&D report
- `truecolor/`: shared color code
- `experiments/`: one folder per test, with its code and report
- `scripts/`: downloads the research code and photos
- `tests/`: automatic checks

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
- Clothes photos: CC0. `app/sample.jpg` is one of them, with yellow light added

The app itself uses none of the non-commercial code. Only the experiments do.

If this project ever earns money, the non-commercial parts must be replaced or licensed.
