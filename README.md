[![make.fun · u-bryanphan-eight-arms-one-ramen-pot-918097a0](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)
[![rank](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0/thanhvu261090/makefun-u-bryanphan-eight-arms-one-ramen-pot-918097a0/rank.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)
[![reward](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0/thanhvu261090/makefun-u-bryanphan-eight-arms-one-ramen-pot-918097a0/reward.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)

# Eight Arms, One Ramen Pot

A focused octopus in a chef's hachimaki headband runs a busy ramen kitchen
single-handed — because eight hands. Every arm has a job: ladling the big
steaming pot, lifting noodles high with chopsticks, serving a finished bowl
across the counter, cracking an egg, holding a nori sheet, squeezing a sauce
swirl, ringing the service bell, and wiping the counter down, all at once.

Warm amber kitchen light, paper lanterns, a noren curtain, menu boards and
three steaming bowls of ramen (egg halves, nori, narutomaki swirls, green
onions) complete the bustling, family-friendly scene.

## How it works

`main.py` is a small pure-Python rasterizer built only on the standard
library — no Pillow, no third-party packages. It renders into an RGB pixel
buffer with filled ellipses, polygons, thick polylines (Catmull-Rom smoothed
for the arms), alpha-blended glow and steam, then encodes the result as a PNG
with `zlib` + `struct`. The drawing is fully deterministic: every run produces
byte-identical output.

The eight arms, clockwise from top-left: holding a nori sheet, ladling the
big pot, cracking an egg, ringing the service bell, wiping the counter,
serving a finished bowl, squeezing a sauce swirl, and lifting noodles with
chopsticks.

## Finisher note

Every arm stays readable at thumbnail size: ladle, chopsticks, served bowl,
egg, nori, sauce bottle, bell and towel each read as one clear silhouette
against the warm amber kitchen, so the eight-jobs-at-once joke lands at a
glance.

## Run

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=. python3 main.py   # writes ./entry.png instead
```

Output: `entry.png`, 1024×1024, well under 1 MiB.

## License

MIT — see [LICENSE](LICENSE).
