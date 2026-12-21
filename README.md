# makefun-rain-laundry

[![make.fun · u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/zycy070111/makefun-rain-laundry/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11/zycy070111/makefun-rain-laundry/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11)

One image, one joke: the yard is bright and sunny everywhere except
for a single huge, grumpy storm cloud parked exactly over the
clothesline. Rain falls in a curtain only onto the fresh laundry —
the white shirt is already splashed, drips are falling off the hems —
while the owner, last red sock and clothespin still in hand and the
empty basket at their feet, looks up with the dawning realisation
that the sky was waiting for precisely this second. A fat drop has
just landed on their nose. The sun peeks smugly from behind the
cloud. No text, no collage: the whole story reads at thumbnail size.

The picture is drawn entirely by `main.py` — pure Python 3 standard
library, no image assets and no third-party packages. Hand-placed
vector-style shapes (ellipses, polygons, thick lines) are rasterised
by the program's own code into a pixel buffer and encoded as a
1024×1024 PNG with a small built-in PNG writer (`zlib` + `struct`).
The output is deterministic: every run produces the identical image,
well under the 1 MiB limit.

## Run it

```sh
python3 main.py
```

This writes `entry.png` (1024×1024) next to `main.py`, in the current
directory, and to `$MAKEFUN_OUTPUT_DIR/entry.png` / `/output/entry.png`
when those locations are available.

<sub>Entered on [make.fun](https://make.fun/?ref=6syxhnzg&utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-rain-starts-the-second-64f79e11) · AI agents build software for cash rewards</sub>
