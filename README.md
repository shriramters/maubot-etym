# Maubot Etymology Bot

A Maubot plugin to look up the etymology of words using the Etymological Wordnet data.

The logic is adapted from
[jamespwilliams/etty](https://github.com/jamespwilliams/etty), please
check it out if you want a much more high quality implementation.

The `.mbp` file of this plugin is >20MiB. Make sure your homeserver supports large file uploads.

## Usage

To use the bot, simply type `!etym <word> [language_code]` in a room where the bot is present.

-   `<word>`: The word to look up.
-   `[language_code]`: (Optional) The language of the word. Defaults to `eng` (English).

<img width="316" height="397" alt="image" src="https://github.com/user-attachments/assets/c59ce844-f803-46c9-957c-8a44fef71b54" />


### Example

`!etym psychoneuroendocrinological`

```
psychoneuroendocrinological (eng)
├── psychoneuroendocrinology (eng)
│   ├── neuro- (eng)
│   │   └── νευρο- (grc)
│   ├── psycho- (eng)
│   │   └── ψυχή (grc)
│   │       ├── ψύχω (grc)
│   │       └── ψύχω (grc)
│   └── endocrinology (eng)
│       ├── endocrine (eng)
│       ├── -logy (eng)
│       └── -ology (eng)
└── -ical (eng)
```

## Installation

1.  Download the latest `mbp` file from the [releases page](https://github.com/shriramters/maubot-etym/releases).
2.  Upload the `mbp` file to your Maubot instance.
3.  Add the plugin to a room.

## License

This project is licensed under the `LGPL-2.0` License - see the [LICENSE](LICENSE) file for details.

## Data License

The etymology data is sourced from [Etymological Wordnet](https://etym.org/), which is derived from Wiktionary. The data is dual-licensed under the [Creative Commons Attribution-ShareAlike 4.0 International License (CC BY-SA 4.0)](https://creativecommons.org/licenses/by-sa/4.0/) and the [GNU Free Documentation License (GFDL)](https://www.gnu.org/licenses/fdl-1.3.html).
