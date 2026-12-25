# Animastar: English translation

A fan-made English translation of **Animastar** (アニマスター), a Japan-only Dreamcast game from 2000
about finding, raising and racing creatures called Anima.

![Title screen](images/title.png) ![The ranch](images/ranch.png)
![Talking in town](images/town.png) ![The town square](images/square.png)
![A race](images/race.png) ![The race line-up](images/lineup.png)

## What is translated

- **Text:** the story, the ranch, the towns, races, quests, the Anima Book, items and help text.
- **Graphics:** menus, buttons and labels that are drawn as pictures, and the 3D lettering in races.
- **Names:** Anima, people, places and farms. Your first Anima is called Pamtaro.
- **Keyboard:** the name keyboard opens on English letters.

The logo on the title screen is left in Japanese on purpose.

## How to play

You need your own copy of the Japanese game, as a CUE/BIN disc image with three tracks. **No game files are included here, so please don't ask for them.**

| Original file | Size (bytes) | CRC32 | SHA-1 |
|---|---|---|---|
| Track 1 | 705,600 | `2A231B61` | `9fec224262632381c3f6d53eb0a2be244628e910` |
| Track 2 | 2,302,608 | `A9684D33` | `1312a9ce85a306e731945dc0e97a047b2a7c6187` |
| Track 3 | 1,185,760,800 | `1AB00F03` | `f9c2623b75074f117ad7b9b3ffde8bf7bbe32376` |

Only track 3 is changed by the patch.

### With Python 3 (makes a GDI for GDEMU or an emulator)

Download this whole repository, then run:

    python3 apply_patch.py "Animastar (Japan) (Track 3).bin" patch/animastar-english-v0.6.2.xdelta "Animastar (English)"

It checks your files, patches the game and makes a new folder with `disc.gdi` and its three tracks. Your original files are not changed. For GDEMU, copy the four files into a numbered folder on the SD card.

### With an xdelta patcher (keeps CUE/BIN)

1. Make a copy of the folder with your original game.
2. Open a patcher that can read `.xdelta` files, such as Delta Patcher.
3. Choose track 3 and the `.xdelta` file from the [`patch`](patch) folder, then apply it.
4. Give the new file the same name as the original track 3 and open the `.cue` file in the copied folder.

The patched track 3 should be 1,185,760,800 bytes with CRC32 `C8FE038F`.

## Testing

This is a work in progress. The previous build, v0.6.1, was played on a real Dreamcast with GDEMU, including a visit to town and a race. Version 0.6.2 only changes how the race record is worded, and was tested in the Flycast emulator.

## Known issues

- The whole game has not been played through in English yet, so later parts may have problems. Save often.
- The later towns have been checked file by file but not visited in the game.
- Pages for Japanese characters are still on the name keyboard.
- Saves made with the original game or an early build keep the names they were made with, such as ぱむたろう for Pamtaro. Start a new game to get the English name.

Found a bug or some leftover Japanese? Please open an [issue](../../issues) and say where you were in the game. A photo or screenshot helps a lot.

## Changes

- **v0.6.2:** First public release.

## Credits

- **fursoftware:** project and testing on a real Dreamcast
- **Claude (Anthropic):** translation, programming and testing
- **Noto Sans** and **Noto Serif** (SIL Open Font License), used for lettering in the graphics
- **Flycast**, used for testing
- **xdelta**, used to make the patch

This is an unofficial, non-commercial fan project. It is not affiliated with or endorsed by AKI, Sega or anyone else who made the game.
Animastar belongs to its respective owners.
