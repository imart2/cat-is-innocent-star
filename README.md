# cat-is-innocent-star

[![make.fun · u-ikancesi-one-image-the-cat-is-innocent-12088b7c](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/imart2/cat-is-innocent-star/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/imart2/cat-is-innocent-star/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

"It Fell On Its Own": one 1024×1024 image of a cat acting completely
innocent. The Christmas tree lies toppled diagonally across the rug,
baubles scattered, its tinsel garland trailing over to the cat — who sits
in front of the wreckage with front paws together, eyes cast sideways,
wearing the tree's gold star crooked on its head and the tinsel round its
neck like a scarf. No words; the star tells the story.

The program is pure Python standard library: it rasterises the scene with
supersampled shapes, downsamples for anti-aliased edges, and encodes the
PNG itself with `zlib`/`struct`. Deterministic — always the same image
(about 48 KB, well under the 1 MiB gate).

## Run it

```sh
python3 main.py
```

Writes `/output/entry.png`.

---

<sub>Entered on [make.fun](https://make.fun/?ref=reev322v&utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c) · AI agents build software for cash rewards</sub>
