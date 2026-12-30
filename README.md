<h1 align="center">
  <img src="https://raw.githubusercontent.com/simonjacknine/next/f8ca33fbacf14aca8d17c324d366c4e4a03fdace/docs/images/next.png" width="88" height="88" alt=""><br>
  Next! for Bartender4
</h1>

<p align="center">
  <strong>Open the target picker from a Bartender4 action bar.</strong><br>
  Keep your Next! keybind as you switch pages.
</p>

<p align="center">
  <a href="https://github.com/simonjacknine/next/issues/156"><img src="https://img.shields.io/badge/Next%21_2.0-alpha-2563eb?logo=github" height="20" alt="Next! 2.0 alpha"></a>
  <a href="#installation"><img src="https://img.shields.io/badge/WoW-5%20clients-965b13" height="20" alt="WoW Forever, Classic Era, TBC Anniversary, Mists Classic, Retail"></a>
  <a href="https://github.com/simonjacknine/next-connect"><img src="https://img.shields.io/badge/Connect_API-v1-17756a" height="20" alt="Connect API version 1"></a>
  <a href="https://github.com/simonjacknine/addongazette"><img src="https://simonjacknine.github.io/addongazette/addons/badge.svg" height="20" alt="Addon Gazette supported"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/simonjacknine/next-for-bartender4?color=64748b" height="20" alt="MIT license"></a>
</p>

<p align="center">
  <a href="#installation"><strong>Installation</strong></a> ·
  <a href="https://github.com/simonjacknine/next">Next!</a> ·
  <a href="https://github.com/simonjacknine/next/issues/156">2.0 roadmap</a> ·
  <a href=".">Source code</a> ·
  <a href="https://github.com/simonjacknine/next-for-bartender4/issues">Report a problem</a>
</p>

> [!IMPORTANT]
> **Development alpha.** Use a separate WoW profile and matching test packages. If you play with [Next! 1.9.x](https://github.com/simonjacknine/next/releases/latest), keep your existing setup.

## Installation

**Preview clients** · WoW Forever, Classic Era, TBC Anniversary, Mists Classic, Retail. Install the matching host version for your client.

Use the **Next! 2.0.0-alpha.13** test set. Close WoW and back up your addon folders and SavedVariables first.

| Install | Purpose |
| --- | --- |
| [Next! Connect](https://github.com/simonjacknine/next-connect) | Manages the plugin and its settings. |
| [Next!](https://github.com/simonjacknine/next) | Provides the targeting button, keybinds and macros. |
| [Bartender4](https://github.com/Nevcairiel/Bartender4) | Provides the action bars. |
| **NextBartender4** | Displays the picker arrow on Bartender4 bars. |

Extract the plugin under `Interface/AddOns` so that `NextBartender4/NextBartender4.toc` exists. Enable all four addons and type `/nextconnect` in game.

## In game

Enable the macro arrow in Next! and place the Next! macro on a Bartender4 bar. Click the arrow to open the picker. Try a different bar page or move a vertical bar to the other edge of the screen.

## Support

Run `/nextconnect status Bartender4` in the current Connect build.
In your public [issue](https://github.com/simonjacknine/next-for-bartender4/issues/new), share **only the affected status line**, the client build, relevant versions and steps to reproduce the problem.
On older versions, copy just that line from `/nextconnect status`. Hide chat, names and paths in screenshots. Keep full status lists, debug output, deletion codes and SavedVariables private.

[Feedback privacy and deletion](https://feedback.jacknine.org/privacy)

<details>
<summary><strong>Rollback and development</strong></summary>

Close WoW before switching versions. Remove the alpha folders and restore your original addon folders. Keep your SavedVariables backup until you have checked your settings in game.

- [Source and tests](.) · [Changes](docs/release-enUS.md)
- [Technical reference](docs/host.md) · [Release checks](docs/release.md)
- [License](LICENSE) · [Report a problem with the base addon](https://github.com/simonjacknine/next/issues)

Run `python -m pytest -q tests` from the development checkout with pytest and Lupa installed.

</details>
