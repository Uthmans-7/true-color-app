# True Color App: R&D Report 1

- **Owner:** Muhammad Usman
- **Date:** 29 December 2026
- **Status:** First desk research and small benchmark done. Test on real clothes photos not done yet.
- **Read first:** `true-color-app-discussion.md` (the problem, the idea and the agreed version 1)

> **Update after Test 1:** WB_sRGB was not reliable on clothes photos, so it is no longer the
> main candidate. See `experiments/test_1_clothes/report.md`.

---

## 1. Result in short

- We do not need to start from scratch. The automatic color fix already exists as open research code.
- **Best candidate: WB_sRGB** (York University and Adobe Research, 2019). In a small test it cut the color error from 14.9 to 2.7, without a GPU.
- Its license is **non-commercial**. That suits the current goal, but not a paid product.
- Letting the user pick from 6 versions helps a lot when the automatic fix is weak, and only a little when it is already good. It works as a safety net.
- **This is not proven for our use yet.** The test had only 4 scenes, from the same research group's sample data, and no shop photos of clothes.
- **Next step:** test on 10 real clothing items before building.

---

## 2. What we wanted to find out

Version 1 is: take pic → auto-fix → 6 versions → tap the closest → share, plus a "wrong shirt?" button.

1. Is there existing work we can reuse for the auto-fix?
2. Are we allowed to use it?
3. How well does it work compared with a simple method?
4. Does picking from 6 versions really help?

---

## 3. Existing work

The technical name for this problem is **white balance correction**. Our case is the harder kind, because a normal phone photo (JPEG, "sRGB") has already been processed by the camera. Many newer methods need raw camera data, which we don't have.

License details were read from each project's repository on 29 December 2026.

| Project | What it does | Works on normal photos? | License | Use for us |
|---|---|---|---|---|
| **WB_sRGB** (CVPR 2019) | Corrects a photo with wrong white balance | Yes | CC BY-NC-SA 4.0, non-commercial | **Main candidate for auto-fix** |
| **Interactive WB** (CIC 2020) | Color fix guided by colors the user selects | Yes | CC BY-NC-SA 4.0, non-commercial | Useful reference; code is in Matlab |
| **Deep White-Balance Editing** (CVPR 2020) | Neural network for correcting and editing white balance | Yes | CC BY-NC-SA 4.0, non-commercial | Backup option, not tested |
| **Mixed-illuminant WB** (WACV 2022) | Handles two different lights in one scene | Yes | CC BY-NC-SA 4.0, non-commercial | Possible later, for shops with mixed light |
| **WB LUTs** (2024) | Fast correction using lookup tables | Yes | No license file found | Avoid unless the authors give permission |
| **WB color augmenter** (ICCV 2019) | Creates realistic "wrong light" versions of a photo | Yes | MIT, commercial use allowed | Making test or training data |
| **C5** | Estimates the light across different cameras | No, needs raw data | Apache 2.0 | Skip for now |
| **Time-Aware AWB** (ICCV 2025) | Very small model that also uses capture time | No, needs raw data | CC BY-NC-SA 4.0, non-commercial | Skip for now |

### What the license means

- **CC BY-NC-SA 4.0:** we can use and change the code for non-commercial work. We must credit the authors, and share our changed version under the same license.
- **If the project ever earns money,** we need a commercial license from the authors, or our own model. The MIT augmenter could help create training data for that.
- This is a plain reading of the licenses, not legal advice.

---

## 4. AI image generators: not recommended

Tools such as Gemini or GPT image models redraw the picture instead of only changing its color. Photoroom tested leading models on 850 products, and the best one kept the product accurate in only 29% of results. We need the shirt to stay exactly the same and only the color to change.

Photoroom sells a product in this area, so it has an interest in this result. We did not test these tools ourselves.

---

## 5. Benchmark

### How it was done

- **Photos:** 13 photos with wrong color, from 4 scenes, each with a known correct version. They came from the sample files in the WB_sRGB and Deep White-Balance repositories. One of the four scenes was taken with a mobile phone.
- **Size:** photos were resized to 600 × 400.
- **Measure:** Delta E 2000, the difference from the correct color. About 2 is barely noticeable, 5 is noticeable, 10 is clearly wrong.
- **Area:** the middle of the photo, because version 1 assumes the item is there.
- **Averaging:** each scene counts equally.

### Auto-fix only

| Method | Average error | Mobile | Cube+ | Canon | MIT-Adobe 5K |
|---|---|---|---|---|---|
| Original photo | 14.9 | 14.9 | 17.3 | 16.8 | 10.8 |
| Gray world (classic) | 10.1 | 7.6 | 15.5 | 11.4 | 6.0 |
| Shades of gray (classic) | 9.5 | 8.0 | 12.8 | 10.1 | 7.1 |
| **WB_sRGB** | **2.7** | **1.9** | **4.5** | **2.4** | **1.9** |

WB_sRGB took about **0.05 seconds per photo** on a small 2-core CPU. The default model files are about 24 MB.

### Auto-fix plus picking from 6

Two sets of 6 versions were tried:

- **Set A:** auto-fix, yellower, bluer, darker, brighter, less strong color
- **Set B:** auto-fix plus 5 different light tints

"Best pick" assumes the user always picks the closest version. "Second-best pick" shows what happens when they are slightly wrong.

| Starting point | Set | No pick | Best pick | Second-best pick | Two rounds of picking |
|---|---|---|---|---|---|
| Shades of gray | A | 9.5 | 5.7 | 9.1 | 4.7 |
| Shades of gray | B | 9.5 | 5.1 | 6.6 | 4.4 |
| WB_sRGB | A | 2.7 | 2.6 | 3.2 | 2.2 |
| WB_sRGB | B | 2.7 | 2.7 | 4.9 | 2.4 |

### What this tells us

1. **A good auto-fix matters most.** WB_sRGB alone beat the simple method even with perfect picking.
2. **Picking protects us when the auto-fix is wrong.** With the weak fix, one good pick cut the error by about 40 to 45%.
3. **A wrong pick can make a good fix worse,** for example 2.7 to 4.9 with set B. So the plain auto-fix must always be one of the 6.
4. **Which 6 to show depends on the auto-fix.** Set A suits a strong fix. Set B suits a weak one. We start with set A and check it on real photos.
5. **A second round gives a small extra gain.** It is not needed for version 1.

---

## 6. Limits of this test

- Only 4 scenes, so the averages can move a lot with new photos.
- The samples come from the same research group that made WB_sRGB, and may overlap with the data behind its model. Its score is probably better here than it will be on our photos.
- The input photos have strong color errors. Modern phones often do better by themselves, so the real improvement may be smaller.
- No clothing or shop photos were used.
- The user's pick was simulated. No real person was tested.
- The effect of the user's screen was not included.

---

## 7. Proposed plan

| Step | What | Move on when |
|---|---|---|
| 1 | Test WB_sRGB on our own clothes photos | It clearly beats the original phone photo on most items |
| 2 | Backend in Python and FastAPI: photo in, 6 versions out | It works reliably with normal phone photos |
| 3 | Simple phone web page: take pic, see 6 close-ups, tap, share, plus the "wrong shirt?" button | The full flow works on a phone |
| 4 | Try it with friends using real clothes | The picked version is closer for 7 or more out of 10 items |

**Privacy note:** in this plan photos are sent to a server. The method is light enough that running it on the phone later looks possible, but this has not been tested.

**If step 1 fails:** try Deep White-Balance Editing next, then mixed-illuminant WB, before thinking about training our own model.

---

## 8. Photos needed for step 1

- **10 clothing items, 2 photos each.** One in bad indoor or shop light, one near a window in daylight.
- **Mix of colors,** including navy, black, maroon, olive and white. Dark and similar shades are likely to be the hardest.
- **Same position** in both photos, with the item in the middle.
- **Filters off,** and original files instead of WhatsApp copies, because WhatsApp compresses them.

The daylight photo is only a rough "real color", because the phone also processes that photo. The final judgment should be a person comparing with the real item.

---

## 9. Open questions

- Does WB_sRGB keep dark colors apart, such as navy and black?
- How does it behave when one big single-color shirt fills the photo?
- How often are there two different lights in real shop photos?
- How different should the 6 versions be so people can see the difference?

---

## 10. Sources

- WB_sRGB: https://github.com/mahmoudnafifi/WB_sRGB
- Interactive WB paper: https://arxiv.org/abs/2009.12632
- Interactive WB code: https://github.com/mahmoudnafifi/Interactive_WB_correction
- Deep White-Balance Editing: https://github.com/mahmoudnafifi/Deep_White_Balance
- Mixed-illuminant WB: https://github.com/mahmoudnafifi/mixedillWB
- WB LUTs paper: https://arxiv.org/abs/2404.10133
- WB LUTs code: https://github.com/skrmanne/3DLUT_sRGB_WB
- WB color augmenter: https://github.com/mahmoudnafifi/WB_color_augmenter
- C5: https://github.com/mahmoudnafifi/C5
- Time-Aware AWB: https://github.com/mahmoudnafifi/time-aware-awb
- Photoroom product fidelity test: https://www.photoroom.com/blog/fidelity-gap-ai-product-photography
