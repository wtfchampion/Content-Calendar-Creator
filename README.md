# Champ Studio Content Calendar Builder

A Python desktop application and command-line tool for designing branded monthly content calendars. It renders a high-resolution calendar with event bars, custom colors, icons, logos, and configurable visual styles.

## Features

- **Desktop GUI:** Edit calendar settings, text, and events; view a live preview; and export a PNG.
- **Command-line rendering:** Generate a calendar without opening the GUI.
- **PNG and SVG output:** The CLI writes a raster PNG and the corresponding SVG source.
- **Customizable events:** Set event date ranges, rows, colors, icons, decorations, and bar shapes.
- **Reusable configuration:** The GUI can save and load calendar settings as JSON and automatically saves its latest state on exit.
- **Browser-based rendering:** Uses Microsoft Edge or Google Chrome when available, otherwise Playwright's Chromium.

## Requirements

- Python 3.9 or later
- The Python packages listed in [`requirements.txt`](requirements.txt)
- Tkinter for the desktop GUI (usually included with Python; some Linux distributions package it separately)
- Microsoft Edge or Google Chrome, or Playwright's Chromium browser

Pillow is used for GUI image previews, logo processing, and image icons. Playwright renders the calendar SVG as a PNG.

## Installation

From the project directory, install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

The application first tries to use an installed Edge or Chrome browser. If neither is available, install Playwright's Chromium:

```bash
python -m playwright install chromium
```

## Usage

### Desktop application

```bash
python main.py
```

The GUI has **General**, **Texts**, and **Events** tabs, plus a preview and export controls. Use **Save PNG…** to export the current calendar. **Save config…** and **Load config…** manage JSON configuration files; the most recent GUI state is also saved as `champ_calendar_config.json` beside `main.py` when the application closes.

### Command line

```bash
python main.py --cli
```

The CLI uses the `CONFIG` and `EVENTS` values defined in `main.py`. It writes the PNG to the configured output path and writes an SVG with the same base filename alongside it. Relative output paths are resolved from the application directory. Relative asset paths are checked from the current working directory first, then from the application directory. The CLI does not load the GUI's saved JSON configuration automatically.

## Configuration

To customize CLI output, edit the `CONFIG`, `THEMES`, and `EVENTS` definitions near the beginning of `main.py`.

### Calendar settings

`CONFIG` controls the output filename and scale, year and month, main color, weekend weekdays, logo path, text labels, frame style, default event-bar shape, watermark, and minimum number of event rows. The design canvas is 1,980 pixels wide at scale 1; the PNG dimensions are multiplied by the selected scale.

Color values use `#RRGGBB`. Built-in themes are `yellow`, `green`, `cyan`, `purple`, `red`, `orange`, `pink`, and `white`; event colors can also be supplied directly as hex values.

### Events

Each entry in `EVENTS` is a dictionary with required `name`, `start`, and `end` fields. `subtitle` is optional. Dates are day numbers within the selected month, inclusive.

```python
dict(
    name="Product launch",
    subtitle="NEW RELEASE",
    start=8,
    end=12,
    theme="cyan",
    icon="bolt",
    row=0,
)
```

Optional event fields include:

| Field | Description |
| --- | --- |
| `theme` | A built-in theme name or a `#RRGGBB` color. |
| `color` | A `#RRGGBB` color override. |
| `row` | Zero-based row. If omitted, the renderer finds the first row without a date overlap. |
| `icon` | `logo`, `leopard`, `gauge`, `secret`, `download`, `bolt`, `star`, `gear`, `image`, `svg`, or `none`. |
| `icon_image` | Image path used when `icon="image"`. |
| `icon_svg` | SVG markup used when `icon="svg"`; the drawing is expected to be centered around `(0, 0)` and roughly within ±50 units. |
| `deco` | `none`, `chevrons`, `editing`, or `speed`. |
| `shape` | `chamfer`, `chamfer2`, `cut4`, `rect`, `slant`, or `arrow`. |
| `auto_color` | When true, use the icon's resolved color for event styling: its logo color (or the main color) for a logo, or the dominant color for an image. |
| `logo_color` | Hex color override for a logo icon. |
| `icon_panel` | Set to false to hide the panel and divider behind the icon. |

Overlapping events can share a row, but the renderer reports a warning. Assign separate rows to keep their bars distinct.

### Assets and fonts

Set `CONFIG["logo_path"]` to a transparent PNG logo. The configured default filename is not included in the repository; if the file is absent, the calendar is rendered without the logo and a warning is printed. Image icons can use PNG, JPEG, or WebP files.

Anton and Inter are requested from Google Fonts during rendering. An internet connection allows these fonts to load; system fallback fonts are used when they are unavailable.

## Output and troubleshooting

- **No browser found:** Install Edge or Chrome, or run `python -m playwright install chromium`.
- **Logo or image icon missing:** Check that the asset path exists. Relative paths are checked from the current directory and then from the directory containing `main.py`.
- **Event date validation error:** Ensure `1 <= start <= end <=` the number of days in the selected month.
- **Text does not fit:** The renderer compresses text that exceeds its available width and reports affected text in the CLI output or GUI status.
- **GUI unavailable:** Confirm that Tkinter is installed for the active Python environment. CLI rendering does not start the Tkinter interface.

## License

See [`LICENSE`](LICENSE) for license terms.
