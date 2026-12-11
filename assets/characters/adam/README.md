# AL-MA2LOOB approved 2D character assets

The 2D compositor is ready for layered transparent PNG artwork. It deliberately refuses to render if approved art is missing; it never substitutes a newly invented character.

## Adam layer package

Create this folder: `assets/characters/adam/`

Each PNG must be RGBA, transparent outside the artwork, and exactly 720x1280 so pivots align:

- `body.png` — torso and hoodie
- `head.png` — complete head and hair
- `left_arm.png`, `right_arm.png`
- `left_leg.png`, `right_leg.png`

Keep each limb in its natural neutral pose. Include enough overlap under the torso/head to avoid visible gaps when rotating. These parts must be cut from the owner-approved AL-MA2LOOB character reference, not redesigned.

## rig.json

After the artwork has been reviewed and explicitly approved by the owner, add a manifest like this. Pivot coordinates are pixel positions on the 720x1280 canvas:

```json
{
  "character": "Adam",
  "approved_artwork": true,
  "canvas": { "width": 720, "height": 1280 },
  "layers": [
    { "name": "left_leg", "file": "left_leg.png", "z": 1, "pivot": [300, 1000], "motion": "left_leg" },
    { "name": "right_leg", "file": "right_leg.png", "z": 2, "pivot": [420, 1000], "motion": "right_leg" },
    { "name": "body", "file": "body.png", "z": 3, "pivot": [360, 780], "motion": "body" },
    { "name": "left_arm", "file": "left_arm.png", "z": 4, "pivot": [260, 700], "motion": "left_arm" },
    { "name": "right_arm", "file": "right_arm.png", "z": 5, "pivot": [460, 700], "motion": "right_arm" },
    { "name": "head", "file": "head.png", "z": 6, "pivot": [360, 500], "motion": "body" }
  ]
}
```

The pivots above are examples only; set them to the real joints in the supplied artwork. The compositor uses z-order, pivot rotation, and a restrained vertical jump loop.

## Approval and safety
- Never set `approved_artwork` to true until the owner confirms the layers match the approved reference.
- Keep the original master reference unchanged.
- The manual GitHub Actions workflow is not to be run until artwork and manifest are present and the owner explicitly approves the cloud test.
