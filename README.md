# PadoVia map fonts

Public SDF glyph banks for the optional Las PadoVias map theme. These files contain font glyphs only; map data and map styles are not included.

- **LasPadoviasDisplay** retains the BarlowCondensedBold glyphs used by the reference demo.
- **LasPadoviasText** retains the InterMedium glyphs used by the reference demo.
- Missing glyphs use Noto Sans Regular. All 256 BMP ranges are provided.

The composite banks have new names. Original glyph bitmaps and metrics are preserved byte for byte. Source revisions and font licenses are in `las-padovias-v1/sources.json` and the adjacent license files. All fonts are distributed under SIL OFL 1.1. The glyphs are requested on demand and are not an app download.

Run `python3 generate.py` to regenerate the font banks. Python 3 standard library only.

Consumers should pin the repository commit in their glyph URL:
`https://raw.githubusercontent.com/PadoVia/padovia-map-fonts/<commit>/las-padovias-v1/{fontstack}/{range}.pbf`
