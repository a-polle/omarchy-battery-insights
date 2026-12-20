# Battery Insights for Omarchy

See how much energy your laptop used on battery, how much charge it can still hold, and what a full charge would last at your recent average draw. Battery Insights replaces the rotating phrases under **Battery** in Omarchy's power panel. It keeps the stock graph, power profiles and charge limit controls.

Example captions with illustrative values

| Caption | What it tells you |
| --- | --- |
| 7d sampled draw ≈ 84.0 Wh | Energy delivered by the battery during recorded intervals |
| 7d discharge logged · 6.0 h | How much discharge time the estimate covers |
| Above 20% · 18.0 Wh | Energy you can use before reaching a 20% reserve |
| Full at 7d avg ≈ 3.0 h | Estimated runtime from a full charge at the observed average load |

## Install

Tested on Omarchy 4.6.1 with a single laptop battery. Requires Python 3, UPower, systemd's busctl and GNU timeout. No extra Python packages are needed.

Start with the built-in Power widget on your bar. If you use another clone of the power panel, disable that clone first so only one widget handles power shortcuts. Review the plugin before enabling it. Omarchy plugins run with your user permissions.

```sh
omarchy plugin add https://github.com/a-polle/omarchy-battery-insights.git --enable
```

Open the battery panel. While charging or discharging, up to 31 readings rotate every five seconds. Hover over the caption to pause, click to advance or right-click to go back. The full and charge-limit messages take priority. New captions are in English.

To restore the stock widget, run `omarchy plugin disable a-polle.battery-insights`. To update, run `omarchy plugin update a-polle.battery-insights`.

## Reading the estimates

The helper reads UPower when the panel opens and once a minute while open. It stores no history and makes no network requests. It ignores peripheral batteries and skips insights when it cannot identify a single present system battery. Missing history leaves the available hardware readings in place.

The 24-hour and seven-day windows end at the time of the reading. UPower reports changes at irregular intervals. The helper averages adjacent power readings and multiplies by elapsed time. It skips state changes and gaps longer than two minutes. Each direction needs at least five minutes of usable data per window.

These are sampled estimates. Gaps can leave energy uncounted and bias average draw. Check the logged hours before comparing windows. Charging figures refer to the battery side. Wall outlet use also includes the running laptop and conversion losses. Equivalent packs divide recorded discharge by current full capacity. The hardware cycle count comes directly from UPower.

## Where things are

- `Panel.qml` and `Model.js` are based on [Omarchy's power panel](https://github.com/omacom/omarchy/tree/quattro/shell/plugins/panels/power) from 4.6.1. This clone may need changes when Omarchy updates its shell.
- `battery-facts` reads local measurements and calculates the estimates. Run `./battery-facts` to inspect the numeric results.
- `i18n/en.json` contains caption templates. `manifest.json` registers the widget.
- Run `python test.py` for synthetic tests and `omarchy plugin validate "$PWD"` to check the plugin.

Distributed under the MIT license. See [LICENSE](LICENSE).
