# Test 2: Real Light, Real Person

**Status:** planned, not started

## Question

Does a person pick the same version under a yellow bulb and near a window?

## Why it matters

In a yellow-lit shop the real shirt also looks yellowish. The user may then pick a
yellowish version, and the friend gets a yellowish photo. Test 1 could not show this,
because its simulated user always knew the true color.

## What is needed

A small test page that opens on a phone:

- Add a photo and see 6 versions
- Tap the closest one
- Save which version was picked, and in which light

It starts with the classic fix and blends of it, without DeepWB, so photos can stay on
the phone. This means its 6 versions are not the same 6 as in Test 1.

## Steps

Use 3 items: one dark, one bright, one light-colored.

1. Take a photo under a yellow bulb, with some background around the item.
2. Pick the closest version while still under the bulb.
3. Take the item to a window and pick again with the same photo.
4. Keep the phone the same: night mode off, same brightness.

## How to read the result

| Result | Next step |
|---|---|
| Both picks are the same or close | Finish version 1 |
| The picks are very different | Change the design before building more |

Three items cannot prove the idea. They only show whether this problem is big or small.
