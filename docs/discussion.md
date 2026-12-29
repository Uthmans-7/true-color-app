# True Color App: Discussion and Version 1 Scope

- **Working name:** True Color App (placeholder, not final)
- **Owner:** Muhammad Usman
- **Date:** 29 December 2026
- **Status:** Idea agreed, version 1 scope agreed, nothing built yet

**About this document:** it records what was discussed and decided, so a person or an AI agent can pick up the full picture later. It does not cover how to build the app. That is a separate discussion that has not happened yet.

---

## 1. Summary

Photos of clothes and shoes often show a different color from the real item. People send these photos to someone for an opinion, or buy online from them, and then decide on the wrong color.

The idea is an app or feature where you take a photo, the color is brought closer to the real item, and you share it. The key point is that **the person taking the photo has the real item in front of them, so they can pick the version that matches best.**

The goal is "closer to the real color", not "exactly the real color".

---

## 2. The problem

### Situations it covers

- You are in a shop, take a photo of a shirt, and send it to someone to help you decide. They see a different color.
- You buy something online, and the item that arrives is not the color in the photo.

### Why it happens

The color can change at three points:

1. **Light:** shop or room lighting tints the item, for example yellow bulbs.
2. **Camera:** the phone guesses how to correct for the light, and can guess wrong.
3. **Screen:** the other person's phone shows the photo in its own way (brightness, night mode, vivid mode).

Version 1 deals with points 1 and 2. Point 3 is left for version 2.

---

## 3. What we want and don't want

- **Helpful first.** Making money is not a goal at this stage.
- **No separate device.** It should work with just the phone.
- **An app or a feature.** The exact form is still open.
- **Closer is good enough.** An exact match is not the target and should not be promised.
- **Easy and quick.** People already share straight from the camera, so extra effort will put them off.

---

## 4. What already exists

This came from a quick web search on 29 December 2026. It is not a complete list. Small startups and non-English apps may be missing.

| Option | What it does | Why it doesn't solve our problem |
|---|---|---|
| Phones with multispectral sensors (some Huawei, Vivo, Oppo flagships) | An extra sensor reads the light more accurately | Mostly on expensive phones |
| Spectricity S1 | A tiny color sensor made for phones | We found no sign of it being common in phones |
| X-Rite Color-Eye (2017) | Phone app plus a calibration card for shoppers | Listed as discontinued |
| Pantone Color Match Card + Pantone Connect | The card helps the phone camera read color | Made for designers; gives a color code, not a corrected photo |
| ColorChecker card | A 24-color card used to correct photos | About $119; made for photographers |
| Nix Mini 3 | A separate gadget pressed on the item to read its color | About $103 on sale; needs the item in hand; gives a code, not a photo |
| Fabric samples by post | The shop sends a piece of the real cloth | Slow; only some shops offer it |
| E-Color, Verifi (around 2000) | Corrected the shopper's screen | Needed a setup process; did not last |
| CrowdColor (KAIST research, 2015) | Averages the color that real buyers pick | Research only; results varied a lot by color |

**What we took from this**

- The technology to measure color correctly already exists.
- We did not find something easy and cheap for normal people sharing a photo.
- Products that asked shoppers for extra effort (cards, gadgets, setup) did not become everyday habits.

**How common is the problem?** In a 2023 Coresight Research survey of US clothing brands and retailers, color was the second most named return reason at 16%, behind size and fit at 53%. We have no figures for Pakistan.

---

## 5. Rough estimate: how much closer can we get?

A small computer simulation was run with 59 color samples under 5 types of indoor light. The score is the color difference from the real item (Delta E 2000). About 2 is barely noticeable, 5 is noticeable, and 10 is clearly wrong.

| Method | Typical error | Samples that came out close (under 5) |
|---|---|---|
| Phone, bad guess | 10.7 | 7% |
| Phone, normal | 7.9 | 20% |
| Automatic correction only | 5.8 | 39% |
| White paper in the photo | 4.8 | 52% |
| Printed color card in the photo | 1.9 | 87% |

**Read these numbers with care:**

- This is a simulation, not a test on real phone photos.
- How wrong each method guesses the light was assumed, not measured.
- The other person's screen is not included, and it adds more error.
- The "user picks the closest version" idea was **not** simulated. Whether it works is still unproven.

**What it suggests:** automatic correction helps but is not enough by itself. A reference makes a big difference. Normal people won't carry a card, so we use the person holding the real item as the reference.

---

## 6. The core idea

> The real item is in front of the person taking the photo. Let them be the reference.

The app makes the first correction, then shows a few slightly different versions. The person compares them with the real item and taps the closest one. That version is what gets shared.

---

## 7. Final version 1

### The flow

1. **Take the photo.**
2. **The app corrects the color by itself.** No tap is needed.
3. **It shows 6 versions**, each slightly different, as close-ups of the item.
4. **The user taps the one closest to the real item.**
5. **The user shares it**, for example on WhatsApp.

### Agreed details

- **Only one choice is required:** picking the closest version. It has to stay, because only the user can see the real item.
- **The item is assumed to be in the middle of the photo.** The close-ups come from there.
- **A small "wrong shirt?" button** covers the case where another item is in the middle, such as a rack of shirts in a shop. Most people should never need it.
- **The 6 versions differ in simple ways,** for example yellower, bluer, darker, brighter, or less strong.
- **The change applies to the whole photo.** The user shares the normal picture, not the close-up.

### Known limits

- The user judges on their own screen, which may not be accurate.
- The other person's screen can still shift the color.
- Patterned or multi-color items are not specially handled.
- Results will be closer to real, not exact.

---

## 8. Left for version 2

- **Finding the item automatically,** even when it is not in the middle.
- **Cutting out the exact item,** so the others can be blurred or only that item corrected.
- **Helping with the other person's screen:**
  - A strip on the photo with white and grey boxes, the item's color as a clean block, and a simple color name.
  - A link instead of a photo, where the other person matches a white paper to their screen and the photo adjusts.
  - The item shown in two lights, daylight and indoor.
  - A reminder to turn off night mode.
- **Better support for patterned and multi-color items.**

---

## 9. Decisions

| Question | Decision | Reason |
|---|---|---|
| Separate device or card? | No | People won't carry one |
| Is money a goal now? | No | Being useful comes first |
| Promise the exact color? | No, only closer | Light and screens can't be fully controlled |
| Must the user tap the item first? | No, it is automatic | The middle of the photo is usually right |
| What if the wrong item is in the middle? | "Wrong shirt?" button | Covers busy shop photos |
| Fix the other person's screen? | Version 2 | Keep version 1 small |
| Cut out the exact item? | Version 2 | Items in one photo are usually under the same light |

---

## 10. How we will know it works

**The one question for version 1:** is the version the user picks closer to the real item than the normal phone photo?

**Suggested test (not run yet):** photograph 10 clothing items in bad light and use the app on each. Show friends the real item, the normal photo and the picked version. If they say the picked version is closer for 7 or more out of 10, the idea works well enough to continue.

---

## 11. Honest view: is it worth it?

This is the assessment given during the discussion, not a proven result.

- **As a useful tool, learning project and portfolio piece:** yes.
- **As something everyone installs:** doubtful, because sharing straight from the camera is already very easy. It has to be very fast.
- **Main risk:** the user picks on their own screen, so the picked version may not always be closer.

---

## 12. Still open

- The final name.
- Whether it is a separate app or a feature inside something else.
- Whether 6 is the right number of versions.
- Whether to offer a second round of 6 around the first pick. It was suggested but is not part of the agreed flow.
- How to build it. **This is the next discussion.**

---

## 13. Sources

- Multispectral sensors in phones: https://corp.dxomark.com/evaluating-camera-performance-in-complex-multicolored-lighting-environments/
- Spectricity: https://spectricity.com/products/
- X-Rite Color-Eye: https://www.xrite.com/categories/mobile-apps/coloreye
- Color-Eye discontinued (Korean page): https://www.xrite.com/ko-kr/categories/color-matching-apps/coloreye
- Pantone Connect: https://www.pantone.com/pantone-connect
- ColorChecker: https://petapixel.com/2026/09/01/the-colorchecker-a-photographers-best-and-most-colorful-friend-turns-50-years-old/
- ColorChecker price: https://www.newegg.com/p/0TU-0677-00003
- Nix Mini 3: https://www.nixsensor.com/nix-mini/
- Fabric samples example: https://custom.luxire.com/pages/swatches
- E-Color and Verifi: https://www.mytotalretail.com/article/achieve-accurate-online-color-22140/
- CrowdColor paper: https://ic.kaist.ac.kr/files/papers/kim2015crowdcolor.pdf
- Return reasons (Coresight figures): https://www.clickpost.ai/en-us/blog/fashion-ecommerce-return-rate-statistics
