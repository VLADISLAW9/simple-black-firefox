<div align="center">

# Simple Black Firefox

**A pure black theme for desktop Firefox.**  
Vertical tabs, fine Lucide icons, and a quiet clock for your home page.

[**Download ZIP**](https://github.com/VLADISLAW9/simple-black-firefox/archive/refs/heads/main.zip) · [Install](#install) · [Customize](#customize) · [Uninstall](#uninstall)

<img src="docs/preview.png" width="100%" alt="Simple Black Firefox on macOS with a black toolbar, rounded vertical tabs and a slim white clock above the date in English">

</div>

## The design

| | |
| --- | --- |
| **Pure black** | A `#000000` background with a thin `#303030` border around the active tab. |
| **Vertical tabs** | Rounded tabs keep site icons in full color. Close buttons appear on hover or keyboard focus. |
| **Quiet controls** | Thin Lucide icons brighten on hover. A single border frames the address bar. |
| **Local clock** | The clock uses 24-hour time and your local time zone. The date follows your browser’s language preferences. The page works offline. |

## Install

Tested on **macOS** with desktop Firefox. Windows and Linux installers are included but untested. Requires **Python 3.9+** with no extra packages.

1. [Download the project](https://github.com/VLADISLAW9/simple-black-firefox/archive/refs/heads/main.zip), extract it, and open a terminal in the extracted folder.
2. Open Firefox at least once. Visit `about:profiles` and note the **Root Directory** of the profile you want to style.
3. Quit Firefox completely (⌘Q on macOS). Run the command for your platform, then reopen Firefox.

| Platform | Install or update | List profiles |
| --- | --- | --- |
| macOS · Linux | `sh install.sh` | `sh install.sh list` |
| Windows · PowerShell | `py setup.py install` | `py setup.py list` |

If multiple profiles exist, append `--profile "path/to/profile"` to the install command. This also works for Snap, Flatpak, and custom profile locations.

> [!IMPORTANT]
> The default install opens the clock at startup instead of restoring your previous session. Add `--theme-only` to keep your current home page and startup settings. Both modes give Firefox’s built-in New Tab page a blank black background.

## Customize

Use Firefox’s built-in **Dark** theme for the closest match to the preview. The installer leaves your toolbar layout and bookmarks in place.

| To change | Edit |
| --- | --- |
| Colors, spacing, icons and corner radii | [userChrome.css](chrome/userChrome.css) |
| Built-in Firefox pages | [userContent.css](chrome/userContent.css) |
| Clock typography and layout | [index.html](extension/index.html) |
| Date language and time format | [clock.js](extension/clock.js) |

Edit the files in your downloaded copy, quit Firefox, and rerun the installer. To switch between installation modes, uninstall first.

### Optional sidebar layout · macOS

Move navigation, the address bar and a two-column bookmark list above the vertical tabs. Search suggestions open in a centered panel over a dimmed page.

1. Quit Firefox. Add the following line at the **very top** of the downloaded `chrome/userChrome.css` file and rerun the installer with your original options.

   ```css
   @import url("sidebar.css");
   ```

2. Open Firefox with vertical tabs expanded on the left. Set the Bookmarks Toolbar to **Always Show** to see the grid.
3. To switch layouts without restarting, open `about:config` and search for `simple-black-firefox.classic`. If missing, add it as a Boolean. Set it to `true` for the classic top toolbar or `false` for the sidebar.

The following Boolean preferences in `about:config` work without restarting Firefox. Create a preference if missing.

| Preference | Default | When enabled |
| --- | --- | --- |
| `simple-black-firefox.grid` | false | Show four columns of bookmarks with labels below the icons |
| `simple-black-firefox.autohide` | false | Leave a 52 px icon strip and expand on hover or keyboard focus |
| `simple-black-firefox.classic` | false | Return navigation and bookmarks to the top |

Manually collapsing the sidebar or shrinking the window below 760 × 480 CSS pixels temporarily restores the top toolbar. This experimental layout uses Firefox’s native controls. Extra toolbar buttons may move into the overflow menu.

### Show the clock on new tabs

The optional **Simple Black Clock** extension opens the clock whenever you press ⌘T or Ctrl+T. It requests no website permissions.

1. Visit `about:debugging#/runtime/this-firefox`.
2. Click **Load Temporary Add-on** and select [extension/manifest.json](extension/manifest.json) from the extracted folder.
3. Open a new tab.

The temporary extension unloads when Firefox restarts. A permanent install in standard Firefox requires Mozilla signing. The home page clock works independently.

## Uninstall

Quit Firefox and run the matching command from the project folder. Use the same `--profile` path if you supplied one during installation.

| macOS · Linux | Windows · PowerShell |
| --- | --- |
| `sh install.sh uninstall` | `py setup.py uninstall` |

<details>
<summary><strong>Profile changes and backups</strong></summary>

The installer imports the theme into your profile’s existing CSS files. It enables custom stylesheets and vertical tabs. On macOS, it also switches to Firefox-rendered context menus.

Each install, update, and removal creates a local `simple-black-firefox-backup-*` directory in the profile. It contains a copy of `prefs.js`, affected stylesheets, and any previous theme installation. **Keep these backups private.**

Uninstalling removes the theme imports and restores the original values of managed preferences. Updates replace files inside `chrome/simple-black-firefox/`. Existing custom CSS or `user.js` settings can override the theme. Firefox updates may change internal selectors.

</details>

<details>
<summary><strong>Test and package</strong></summary>

Run these commands from the project root. On Windows, replace `python3` with `py`.

```sh
python3 -m unittest
python3 setup.py build
```

Tests use temporary profiles. The build writes the project archive and a separate unsigned clock extension ZIP to `dist/`.

</details>

---

Icons by [Lucide](https://lucide.dev/) · [License notices](chrome/Lucide-LICENSE.txt) · [Report an issue](https://github.com/VLADISLAW9/simple-black-firefox/issues)
