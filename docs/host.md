# Bartender4 launcher bridge

The plugin needs a loaded Bartender4 host and the live `LibActionButton-1.0` registry and callback API. Connect checks readiness before probing. No host lookup runs at file load.

**Client preview** · WoW Forever, Classic Era, TBC Anniversary, Mists Classic, Retail. The [manifest](../tools/product.json) pins the tested interface numbers. Verify the host in game before release.

[Bartender4.toc](https://github.com/Nevcairiel/Bartender4/blob/4.19.3/Bartender4.toc) lists all five interfaces. Check LibActionButton callbacks and layout changes before and after combat.

## Verified upstream sources

Reviewed Nevcairiel's [Bartender4 4.19.3 release](https://www.curseforge.com/wow/addons/bartender4/files/10245408) and [tag ca7f819](https://github.com/Nevcairiel/Bartender4/tree/ca7f819c448bf1a1d6b065f189fd1980b5d38758). The [comparison with upstream c47c45d](https://github.com/Nevcairiel/Bartender4/compare/4.19.3...c47c45dcdeb405c922002fdf048e24250e9dde29) shows changes to StateBar and the locale import script. The discovery and movement methods below are unchanged.

- [Bartender4.toc](https://github.com/Nevcairiel/Bartender4/blob/4.19.3/Bartender4.toc#L1-L22) declares interface 16001 and **All rights reserved**. [Bartender4.lua](https://github.com/Nevcairiel/Bartender4/blob/4.19.3/Bartender4.lua#L5-L7) publishes the AceAddon instance. [GameTypes.lua](https://github.com/Nevcairiel/Bartender4/blob/4.19.3/GameTypes.lua#L8-L22) selects the modern layout on Forever.
- [ActionBar.lua](https://github.com/Nevcairiel/Bartender4/blob/4.19.3/ActionBar.lua#L266-L329) creates global `BT4Button<number>` frames through LAB. Profile edits can move unused buttons to UIParent and later return them to a bar. A layout update follows assignment.
- [ButtonBar.lua](https://github.com/Nevcairiel/Bartender4/blob/4.19.3/ButtonBar.lua#L169-L261) computes grid dimensions and places buttons. [Bar.lua](https://github.com/Nevcairiel/Bartender4/blob/4.19.3/Bar.lua#L302-L357) implements position restore, save, scale and `GetSize()`. The latter reports the visible layout even when the frame anchor measures 1×1.
- [Bar.lua drag handlers](https://github.com/Nevcairiel/Bartender4/blob/4.19.3/Bar.lua#L81-L108) use either native movement or LibSimpleSticky. The bundled `libs/SimpleSticky.lua` lines 61–81, 125–141 and 274 show the bar receiving position writes and snap corrections. Both paths finish with `SavePosition`.
- The release embeds [LibActionButton-1.0](https://www.wowace.com/projects/libactionbutton-1-0) minor 171. Compared against the [WowAce repository](https://repos.wowace.com/wow/libactionbutton-1-0) at `4fd370af977894c9ecf3593f5cc057f851062cc7`. In `LibActionButton-1.0.lua`, lines 91, 285, 317 and 592–598 establish CallbackHandler, registration before creation notification and the fresh button-keyed set. The file header gives the three-clause BSD terms. Bundled `CallbackHandler-1.0.lua` minor 8, lines 49–55 and 80–160, defines function callbacks and removal by receiver and event.

The plugin uses the host's installed libraries. No upstream implementation, libraries or assets are included. The [MIT license](../LICENSE) covers this project's own code.

## Lifecycle and output

- On activation the adapter reads the registry once. It subscribes to `OnButtonCreated` with its own receiver. Creation updates the index immediately. A creation reported during combat requests one new enumeration at the next out-of-combat read. A new library instance gets a new subscription.
- `GetLaunchers(ctx)` returns at most 240 fresh plain records in numeric slot order. Each name must still resolve to the same registered button in `_G`. The current parent supplies one measurement per bar per read. Wider layouts report `horizontal` and taller layouts report `vertical`. Missing, square, invalid or unreadable dimensions and parked buttons omit direction so Core can apply the picker preference.
- Bar method post-hooks call `ctx.SyncLaunchers()` immediately outside combat. The movement-only call `ctx.SyncLaunchers("move")` reuses the existing axes and measures button rectangles. A snapped drag follows position changes while the bar is moving. A free drag uses a private frame with an update script only for the duration of movement. The adapter leaves action buttons and the drag handle untouched.
- Disablement releases the subscription when supported and stops movement tracking. Permanent post-hooks consult the active generation and current bars. Core handles post-combat refresh, slot identity, direction mapping, protected frames and click handling.

## Verification limits

Lua 5.1 tests exercise registry filtering, profile changes, geometry, movement, combat and stale callbacks. A local simulation also used the release's actual LibStub, CallbackHandler, LAB registry reader and bar layout methods with simulated frames. A twelve-button layout rotated from horizontal to vertical and a creation event added the thirteenth record.

WoWHated's Forever index lacks a complete globals list. The Forever UI source shows table-method post-hooks in `Blizzard_EventTrace/Blizzard_EventTrace.lua` line 113. Cross-flavor lint provides static coverage only. Live checks still need real profile changes, snapping and free drags across screen edges, scale changes, combat paging, input and taint monitoring.
