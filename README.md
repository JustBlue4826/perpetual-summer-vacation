# Perpetual Summer Vacation (fan project)

A free, non-commercial, fan-made browser card game inspired by the *Blue Archive* event minigame "The Justice Task Force's Perpetual Summer Vacation" (event: Summer Sky's Promise).

**Play:** https://justblue4826.github.io/perpetual-summer-vacation/ (PC, Android and iPad; can be installed and played offline)

## Disclaimer

- This is an **unofficial fan project**. It is not made, endorsed, sponsored or approved by NEXON Korea, NEXON Games or Yostar, and it is not affiliated with them.
- *Blue Archive*, its characters, names, card illustrations, logos, text and other game material are the property of their respective owners (NEXON Games Co., Ltd., NEXON Korea Corp., Yostar, Inc.). They appear here for fan purposes only, and **no ownership or license is claimed**.
- The project earns no money: no sales, ads, donations or paid features. Please don't sell it or put it behind a paywall.
- **Rights holders:** if you want something changed or taken down, please open an issue on this repository and it will be handled promptly.

Source of the original material: NEXON, *Blue Archive*. Please support the official game: https://bluearchive.nexon.com/

## What is original here

Made for this project: the game code, the effects engine and its sprite sheet, and the scenery (beach, waves, map, rest scene, album, card backs). The scenery is modelled in Blender by the scripts in `tools/blender`, and the effect sprites come from `tools/art`.

## License

Two different sets of terms apply. See [LICENSE](LICENSE) for the exact wording.

| Part | Terms |
| --- | --- |
| Original code and original art listed above | MIT License |
| *Blue Archive* material (character and card art, names, logos, lettering, game text) | **Not licensed.** All rights stay with the owners |
| Fonts in `assets/fonts` (Noto Sans, Noto Sans JP, Lobster Two) | SIL Open Font License 1.1 |

## Run it locally

```
python -m http.server 8000
```

Run this in the project folder, then open http://localhost:8000. After changing any file, run `python tools/build_web.py` so installed copies update.
