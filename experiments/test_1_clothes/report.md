# Test 1: Clothes Under Bad Light

- **Project:** True Color App
- **Date:** 29 December 2026
- **Type:** Computer test. No real bulbs and no real people yet.
- **Picture:** `clothes-test.png` (same folder)

---

## 1. Result in short

- **No automatic color fix is right every time.** Each one fixed some photos and ruined others.
- **Showing 6 different versions and letting the user pick gave the best result.** The color error dropped from 10.0 to 4.8.
- **The photo needs some background.** When the shirt fills the whole photo, every method gets worse.
- **This replaces the first choice in the R&D report.** That report picked WB_sRGB as the main auto-fix. On clothes it was not reliable.

---

## 2. What we wanted to know

1. Which auto-fix works best on real clothes photos?
2. Does letting the user pick from 6 versions help?
3. Does it matter how close the photo is?
4. Which colors are hardest?

---

## 3. How the test was done

**Photos:** 46 items from an open dataset of clothes photographed by ordinary people (CC0, free for any use). They cover 14 color groups: black, navy, blue, red, pink, maroon, purple, olive, green, yellow, beige, brown, white and grey.

**Bad light:** added by computer in two ways, 7 kinds in total.

- **Simple light change (4):** strong yellow bulb, mild yellow bulb, greenish tube light, cool white LED
- **Camera-style errors (3):** made with the WB color augmenter, which copies how cameras get white balance wrong

Two ways were used because each one favors a different kind of fix.

**Framing:** each item was tested twice, once with the whole item in the photo and once as a close-up.

**Total:** 644 bad-light tests, plus 92 tests in normal light to check that the fix does no harm.

**Score:** Delta E 2000 in the middle of the photo, compared with the original photo. About 2 is barely noticeable, 5 is noticeable, 10 is clearly wrong. Lower is better.

**Methods**

| Method | What it is |
|---|---|
| Classic | Shades of gray, a simple formula with no AI |
| WB_sRGB | Research method from 2019 |
| DeepWB | AI model from 2020 |
| 6 mixed versions | The user picks from 6 versions made in different ways |

**The 6 mixed versions**

1. Original photo
2. Classic fix
3. DeepWB fix
4. Halfway between original and classic
5. Halfway between classic and DeepWB
6. Classic fix, slightly bluer

**The user's pick** was simulated, with some random mistakes added so it does not always choose the best one.

---

## 4. Results

### Main result

| Method | Whole item in photo | Close-up |
|---|---|---|
| Bad-light photo, not fixed | 10.0 | 11.0 |
| WB_sRGB | 7.9 | 15.0 |
| DeepWB | 7.9 | 10.8 |
| Classic | 5.0 | 10.1 |
| **6 mixed versions, user picks** | **4.8** | **6.4** |
| 6 mixed versions, perfect pick | 3.9 | 5.5 |

### How often each method made the photo clearly worse

| Method | Simple light, whole | Simple light, close-up | Camera-style, whole | Camera-style, close-up |
|---|---|---|---|---|
| Classic | 1% | 36% | 2% | 30% |
| WB_sRGB | 24% | 58% | 12% | 41% |
| DeepWB | 28% | 40% | 17% | 25% |
| **6 mixed versions, user picks** | **0%** | **3%** | **0%** | **2%** |

This is the strongest reason to let the user pick: it almost never makes the photo worse.

### Photos that were already fine

| Method | Whole item | Close-up |
|---|---|---|
| Not touched | 0.9 | 0.7 |
| Classic | 1.9 | 7.9 |
| DeepWB | 5.0 | 9.4 |
| WB_sRGB | 4.3 | 14.4 |
| 6 mixed versions, user picks | 1.5 | 1.4 |

An automatic fix can damage a good photo. This is why the original must be one of the 6.

### By color (whole item, 6 mixed versions, user picks)

| Color | Bad-light photo | After picking |
|---|---|---|
| Black | 7.9 | 3.1 |
| Beige | 11.9 | 3.6 |
| Maroon | 8.8 | 3.7 |
| Navy | 9.0 | 3.9 |
| Olive | 9.9 | 3.9 |
| Brown | 7.2 | 3.9 |
| Yellow | 8.0 | 4.3 |
| Green | 9.9 | 4.5 |
| Grey | 13.1 | 4.6 |
| White | 13.3 | 4.6 |
| Red | 7.7 | 5.4 |
| Purple | 10.6 | 5.6 |
| Blue | 11.2 | 6.6 |
| **Pink** | 14.7 | **9.6** |

Pink was the hardest. Each color has only 2 to 4 items, so read this table as a hint, not a firm ranking.

---

## 5. The picture

![Comparison of methods on 7 items](clothes-test.png)

**Rows, top to bottom:** bad light, WB_sRGB, classic, DeepWB, original. The closer a middle row is to the bottom row, the better.

**What to look at**

- **White shirt, column 3:** WB_sRGB turned it neon green.
- **Red shirt, column 7:** DeepWB turned it bright green.
- **Blue shirt, column 4:** the classic fix is closest to the original.
- **Pink top, column 5:** no method got it fully right.

---

## 6. What we decided from this

1. Show 6 versions made by **different methods**, not only "yellower" or "bluer" copies of one fix.
2. **Always include the original photo** as one of the 6.
3. Ask the user to **keep some background** in the photo.
4. Do not rely on WB_sRGB.
5. DeepWB is licensed for non-commercial use only. If the project ever earns money, replace it.

---

## 7. Limits

- The bad light was added by computer. Real bulbs are more complicated.
- The user's pick was simulated.
- Photos with plain, neutral backgrounds were chosen, which helps the classic method.
- The original photo was treated as the true color, but it also came from a phone camera.
- The effect of phone screens was not included.

### A problem found after this test

The simulated user always knew the true color. A real person does not. In a yellow-lit shop the real shirt also **looks** yellowish, so the user may pick a yellowish version, and the friend then gets a yellowish photo.

This test cannot show that problem. Test 2 has to check it.

---

## 8. Next: Test 2

**Question:** does a person pick the same version under a yellow bulb and near a window?

- Real clothes, real light, and a real person picking
- The same photo judged twice: once under the bulb, once near a window

**If the picks are close,** the idea is safe to use in shops. **If they are far apart,** the app has to guide the user more strongly, or rely more on its own suggestion.

---

## 9. Sources

- Clothes photos: https://github.com/alexeygrigorev/clothing-dataset-small
- WB_sRGB: https://github.com/mahmoudnafifi/WB_sRGB
- DeepWB: https://github.com/mahmoudnafifi/Deep_White_Balance
- WB color augmenter: https://github.com/mahmoudnafifi/WB_color_augmenter
