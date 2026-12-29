# Test 2: Real Light, Real Person

**Status:** page built and checked, [computer rehearsal](rehearsal.md) done, real test waiting

## Question

Does a person pick the same version under a yellow bulb and near a window?

## Why it matters

In a yellow-lit shop the real shirt also looks yellowish. The user may then pick a
yellowish version, and the friend gets a yellowish photo. Test 1 could not show this,
because its simulated user always knew the true color.

## The test page

`page/index.html` opens on a phone. In each light the person:

1. Matches a white area on the screen to real white paper
2. Picks from 6 plain versions
3. Picks again from the same 6, tinted like the paper in that room

The 6 are: original, halfway, classic, bluer, yellower and pinker. They are shown in random
order without names. Photos stay on the phone. Only colors and picks are saved.

## Steps

Use 3 items: one dark, one bright, one light-colored.

1. Take a photo under a yellow bulb, with some background around the item.
2. Do both picks while still under the bulb.
3. Take the item to a window and do both picks again with the same photo.

The second pick at the window is used as the true color, because the light is close to
daylight and the paper step removes most of the screen's own tint.

## How to read the result

| Result | Next step |
|---|---|
| Difference up to 3 | Close. Picking in a shop is safe |
| Between 3 and 6 | A bit different. Guide the user more |
| More than 6 | Very different. Under yellow light, trust the automatic fix |

Three items cannot prove the idea. They only show whether this problem is big or small.
