# Pixoo Studio

Turn the original **16 × 16 Bluetooth Divoom Pixoo** into a rotating Home Assistant display. Show local time, check tomorrow’s forecast, count down to an event or show two sensor readings on one screen. Home Assistant runs the rotation even when the dashboard is closed.

![Six examples showing local time with weather and seconds, a New York clock, rain with a low of 8 and high of 16, 42 days until a trip, two temperature readings and a door alert](pixoo-examples.png)

*These examples use the integration’s pixel renderer and sample data. The two sensor readings share one screen, one per row.*

[Install](#installation) · [Build a rotation](#build-a-rotation) · [Clocks](#clocks) · [Weather](#weather) · [Countdown](#countdown) · [Entities](#entities) · [Notifications](#notifications) · [Alerts](#priority-alerts) · [Upgrade](#upgrading-from-a-manual-installation) · [Troubleshooting](#troubleshooting)

## Installation

Pixoo Studio 1.0.0 supports one controller and one display. It runs on the Home Assistant host and sends commands through [hass-divoom](https://github.com/d03n3rfr1tz3/hass-divoom). You need Home Assistant 2026.11 or later, administrator access and a working Bluetooth connection to the display.

**Already installed manually?** Read the [migration steps](#upgrading-from-a-manual-installation) before installing from Marketplace.

1. Configure the Pixoo in **Divoom**. In **Developer Tools → Actions**, verify that `divoom.clock` works. Pixoo Studio uses the clock, brightness, text and raw actions available in hass-divoom 1.5.6.
2. Open **Settings → Marketplace → Add from link**. Paste the repository URL below. Connect GitHub if prompted.

   ```text
   https://github.com/maxpowergmc/Pixoo-Studio
   ```

3. Install **Pixoo Studio** and restart Home Assistant. Open **Settings → Devices & services → Add integration → Pixoo Studio**. Skip this step if the previous setup has already been imported.
4. Open **Pixoo Studio** in the sidebar. Expand **Device, weather & priority sensors**. Check **Divoom display** and select the intended device if several are available.
5. Start with one enabled **Clock** slot. Choose a color, turn on **Automatic** and click **Save**. You can close the panel once the clock appears.

New installations need no YAML. The panel is available to administrators.

## Build a rotation

A **slot** is one item in the display schedule. You can use the same type several times with different settings. For example, try this 30-second rotation.

| Order | Type | Settings | Seconds |
| --- | --- | --- | ---: |
| 1 | Clock | Single row · Weather + seconds | 10 |
| 2 | Entities | Indoor and outdoor temperatures, Fixed | 6 |
| 3 | Weather | Home Assistant home, Both | 8 |
| 4 | Countdown | Trip departure, Fixed label `TRIP` | 6 |

Use **+ Add slot** to start a new item or **Duplicate** to copy one. Move items with **↑** and **↓**. Clear **Enabled** to skip an item without losing its settings. **Remove** deletes a slot. Keep at least one slot and press **Save** or **Save & apply** after editing.

- **Minimum seconds** accepts 1–600 seconds. A one-second slot is valid. Bluetooth transfers and network requests can affect timing.
- **Rotation** plays enabled slots in order. **Clock only** includes local and world clocks. **Data only** includes Weather, Countdown and Entities.
- **Display style** is independent for every content slot and notification. **Default** follows the global setting. **Fixed** and **Scroll** override it. Notifications start in Fixed. Display off is a control with no content. Clocks, weather and notices scroll as graphics to preserve colors and icons, using more Bluetooth traffic. Scrolling completes one full pass before rotation advances, even if it takes longer than the minimum. Text uses a snapshot of the value at the start of the pass. Each column travels over Bluetooth, so longer messages and slower connections take more time. The final view stays visible for any remaining time. Priority interruptions and scheduled stops still apply.
- **Automatic** starts or pauses the controller. Pausing stops new sends and can leave the last frame on the display.

## Clocks

Choose **Clock** for the Home Assistant time zone or **World clock** for a saved city. Open **Clock layout** or expand **Browse 12 designs** and select a thumbnail. The gallery uses sample values. Under **Clock colors**, choose **Single color** for matching digits or **Separate colors** for hours, minutes and seconds. The separator follows the hour color. Select a layout with seconds to see **Seconds color**. Each slot remembers its choices when you switch modes.

![Twelve clock designs. The top row shows hours and minutes on one line. The bottom row stacks hours above minutes. Each row has time, time with seconds, weather, weather with seconds, days and days with seconds.](pixoo-clocks.png)

**Single row** puts the 24-hour time on one line. **Stacked** puts hours above minutes. Both offer six choices.

| Design | What appears with the time |
| --- | --- |
| Time | Optional short label. Leave it blank for a centered clock. |
| Time + seconds | Smaller, dimmer seconds on the right and an optional label. |
| Weather | An icon for current conditions. |
| Weather + seconds | The icon sits below the time on the left or beside the stacked hours. Seconds sit at the bottom right. |
| Days | An amber count of calendar days until a selected date. |
| Days + seconds | The day count and small seconds share the space around the time. |

A **Short label** can contain up to four characters. Weather and Days designs use that space for the icon or number. The day counter follows the clock’s time zone, shows `+99` above 99 days and stays at `00` from the target date onward. For a precise target time, use a [Countdown](#countdown) slot.

Seconds update over Bluetooth while the slot is visible. A slow connection can skip a digit.

### Saved cities and world clocks

1. Under **Device, weather & priority sensors**, enable **Allow external lookups** and save.
2. Open **Saved cities**, type at least two characters and click **Search**. Check the region and country before choosing a result. Repeat for other cities.
3. Edit each suggested code if needed. Codes accept up to three letters or digits, such as `NYC`, `BCN` or `BKK`.
4. Add a **World clock**, select the city and choose a layout. For a labeled layout, click **Use** followed by the city code. Duplicate the slot to add another city.

Each city uses its own time zone and daylight saving rules. A saved city clock can keep showing time with external lookups disabled. Its live weather icon needs external lookups. Change any slots or fallback locations using a city before removing it.

## Weather

A **Weather** slot puts the condition icon above the **blue low on the left** and the **amber high on the right**. Choose **Temperature unit** per slot. The low and high are rounded to whole degrees in Celsius (default) or Fahrenheit. This works for Home Assistant forecasts and saved cities. Wind appears as an icon. Other conditions include clear skies, partly cloudy skies, overcast skies, fog, rain, snow, sleet, hail and thunderstorms.

| Forecast | What you see |
| --- | --- |
| Now | Current conditions with today’s forecast low and high |
| Today | Today’s daily forecast |
| Tomorrow | Tomorrow’s daily forecast |
| Both | Today, then tomorrow |
| All | Now, today, then tomorrow |

The available views share the slot duration with at least one second per fixed view or a full pass per scrolling view. For example, **Both** in an eight-second slot gives each forecast about four seconds. Enable **Show city code** for a compact icon with a location label. Use **Code override** to change the label for that slot.

### Weather sources

| Location | How it works |
| --- | --- |
| Home Assistant home | Uses the **Home weather** entity. Automatic selection works when there is exactly one weather entity. Choose a provider supporting daily forecasts for highs and lows. |
| Saved city | Uses the coordinates saved when you selected the city. |
| Follow GPS entity | Reads the latest coordinates of a selected person or device tracker. Choose a fallback such as home, a saved city, public IP or skipping the slot. |
| Home public IP | Estimates the location of the Home Assistant server’s internet connection. A VPN can change the result. |

Only **Home Assistant home** works without external lookups in Pixoo Studio. **Find my city by IP** offers a one-time city suggestion to review and save. Daily forecasts are cached for up to 30 minutes. The clock’s home weather icon reads the current Home Assistant state.

## Countdown

Choose **Countdown**, enter a target date and time in the Home Assistant time zone, then add an event description or an image.

- **Fixed** shows a label of up to four characters and the largest remaining unit. A trip with 42 days left can show `TRIP` above `D 42`. The display switches from days to hours, minutes and seconds as the event approaches. A blank label uses the first four characters of the description.
- **Scroll** shows the event description, up to 80 characters, and the remaining time. It switches to seconds in the final minute.
- **Countdown color** sets the remaining time and DONE color independently for each slot. Fixed labels keep their original color. Scroll uses one color for the full message. The Pixel designer preview uses your selection.
- **Pixel designer** opens a 16 × 10 grid. Draw with a finger or mouse, pick colors, fill connected areas, erase or undo strokes. The preview uses a sample countdown. Choose **Use image** and then **Save**. **Edit image** reopens any drawing or uploaded picture. The display reduces the final frame to 16 colors including black and the countdown color.
- **Countdown image** accepts PNG, JPEG or WebP up to 12 MB. The editor fits the image into 16 × 10 pixels and saves only the small pixel copy. A simple, high-contrast symbol works best. Fixed shows the image above the timer. Scroll shows the description and remaining time, keeping the image saved for Fixed. Choose **Remove image** to return to text.

At the target time the display shows **DONE**. The slot stays in the rotation until you disable or remove it.

## Entities

Show one or two current Home Assistant states on a single screen. Browse all available states in one scrollable list. Search by name, ID, unit or integration when available. Choose a result to apply it. Disabled entities without states are absent. Labels are optional. The previous default label pair A and B is cleared on upgrade. Entities from newly added integrations become searchable once they have a state in Home Assistant.

Choose an entity from the search results to see its unit options. Each row has its own setting. **Original** keeps the Home Assistant unit. Changing display units leaves the original state unchanged.

- **Storage unit** converts byte measurements such as GB, GiB, TB and TiB. 1 TB equals 1,000 GB and 1 TiB equals 1,024 GiB. Percentages and transfer rates are separate measurements. For a percentage, choose a sensor reporting used or free bytes instead if you need a size.
- **Temperature unit** converts temperature readings to °C or °F. Fixed and Scroll show °C or °F. Fixed reserves room for the unit, rounds a value when needed and shows a label initial only when it fits. Weather shows C or F after the high when both readings fit alongside it. Wider pairs use the full row for the numbers.
- Fixed storage readings use up to four digits. LOW means a positive value below 0.001 and HIGH means the rounded number exceeds 9,999. Choose another unit to bring the value into range.

**Example — indoor and outdoor temperature**

1. Add an **Entities** slot and choose your indoor sensor as **Primary entity**. Set **Primary label** to `I`.
2. Choose the outdoor sensor as **Second entity** and set **Secondary label** to `O`.
3. Select **Fixed** and save. Indoor temperature appears in amber above outdoor temperature in blue.

Fixed rows fit about four characters. Short numbers can include the first letter of a label. Longer values can take the whole row. **Scroll** includes longer labels and available units. Use **Clear second entity** for a single reading.

Other useful pairs include humidity and temperature, two battery levels or power and energy use. Pixoo Studio reads the main state. To show an attribute or a calculated value, expose it as a Home Assistant template sensor first. Selecting an entity never triggers its actions. Missing readings can show `--` and a slot with no usable reading is skipped.

## Brightness and schedule

Open **Brightness & schedule**. Set **Day %** and **Night %** from 1 to 100 and select start hours from 0 to 23 in the Home Assistant time zone. For example, use 60% from 07:00 and 10% from 23:00. Scheduled brightness is checked at slot boundaries. Set **Fixed brightness %** to 1–100 to override the schedule, or 0 to follow it. **Change after (minutes)** sets a one-time change to **New brightness %** during automatic playback. Use 0 minutes to disable it. Saving, powering on or restarting Home Assistant resets both timers.

## Display off

The former **Power off** slot only blanks the display. It cannot shut down the battery-powered device. Existing slots keep their settings.

After switching the Pixoo back on, press **Reconnect** to restart the saved rotation and timers without saving pending edits. This enables Automatic and asks Divoom to disconnect, connect and turn the display on before restoring brightness and content. During active rotation Pixoo Studio retries after a failed Divoom action. A deliberate display sleep stays paused until **Reconnect** or **Save & resume**. If the first enabled slot immediately blanks the screen, move or disable it and use **Save & resume**.

In **Rotation**, enable **Automatic** and choose **+ Add slot → Type → Display off**. Place it after a display slot. Set **Display off after (minutes)** to 0 to switch off when reached, or 1–1440 to keep rotating for that many minutes after the first visit. The earliest deadline wins. For a timer that starts immediately, put a delayed Display off slot first.

The display uses `divoom.off` and stays asleep across saves and Home Assistant restarts. Priority alerts pause too. **Save & resume** uses `divoom.on`, enables Automatic and starts from the first slot. Move or disable an immediate first Display off slot before waking. Bluetooth commands and pending weather requests can delay a transition.

## Standalone effects

Choose **Rotation → + Add slot → Type → Effect**. New slots default to **Effect source → Pixoo microphone**. Choose **Microphone effect** 1–12 and set **Minimum seconds**. The built-in microphone reacts to nearby sound and continues working with the panel closed. Music visualizer can stay disabled.

Choose **Studio animations** for K.I.T.T. and the other custom designs. Existing slots keep their previous source. The Pixoo microphone cannot drive Studio animations through the current Bluetooth integration. Use **Test on Pixoo · 5s** to preview it, then **Save & apply**. All seven animations work without a player.

![K.I.T.T. animated voice panel](pixoo-kitt.gif)

**K.I.T.T.** lights the red horizontal segments from the middle outwards. The outer columns mirror each other at a lower level. The indicator lights stay fixed. By default the rhythm is simulated. To use live sound, turn on **Use panel microphone** in the Effect slot and press **Start microphone**. This works independently of Music visualizer. All live slots share one microphone session and skip their turn when the panel microphone is off. The same effect is available under **Music visualizer → Playback animation**. Bluetooth throughput can affect frame rate.

## Sound level

Select **Add slot → Sound level**, choose the duration and save. Pixoo measures room sound with its own microphone and displays its native noise meter. No Home Assistant sensor or media player is required. The slot works independently of Music visualizer. Pixoo Studio starts and stops the meter without receiving audio or decibel readings.

The meter uses the full slot. Earlier animation settings are ignored.

### Sound level schedule

Use **Automatic** with **Rotation** or **Data only**. Existing slots keep **Every rotation**.

- **Daily** uses the Home Assistant time zone. Set a start and an end, a minute limit, or both. The earlier cutoff wins. For example, 22:30 to 01:00 with a 45-minute limit ends at 23:15. Clear the end field to use only minutes. Set minutes to zero for the end time alone.
- **Timer** starts once when you save. Choose 1–1440 minutes. The deadline survives a restart. Choose **Restart on save** to run it again. Changing the minutes or re-enabling the slot also arms a new timer.
- **Continuous** keeps the meter on screen for the window. Leave it off to include the slot in rotation only during that period. Priority alerts and the display off timer can interrupt the meter. When the window ends, normal rotation resumes. Scheduling never powers on a sleeping display.

## Transfer speed

Choose **Rotation → + Add slot → Type → Transfer speed**. Search by entity ID or name. Each result includes its current reading and unit. Pixoo Studio lists Home Assistant sensors with supported rate units, including those from UniFi, a NAS, Transmission or NZBGet when available. Cumulative traffic totals in GB are excluded. Both pickers also detect the data_rate device class. Select an input unit for each source if its rate unit is missing or unrecognized. Only numeric entity states can be converted.

- Pick a primary sensor and optionally a second one. Either can measure any direction. Choose **Clear second entity** in the second search box to switch back.
- Enter up to three letters or digits in each **Code**. Use **Arrow** to mark download or upload, or leave it off. This label does not change the sensor reading.
- Choose one **Display unit** for the slot. Both readings are converted separately. For example, 80 Mbit/s becomes 10 MB/s.
- **Fixed** shows both codes and values together, first in cyan and second in amber, with white values. Blank codes stay blank. The shared unit appears in the panel. Single readings retain the unit on screen.
- **Scroll** includes each code, optional DL or UL, value and unit. Fixed readings refresh once a second from the latest Home Assistant states. LOW and HIGH indicate out-of-range values.
- **Hide when idle** suppresses zero values. A hidden or unavailable reading shows as two dashes if its partner is active. The slot is skipped if neither reading is available.

![Two simultaneous speed readings](pixoo-speed.png)

## Music visualizer

Enable **Automatic → Rotation** and **Music visualizer**. Choose a **Start condition** and an **Effects** group independently.

- **In rotation** displays the effect between slots or between full rotations without a media player.
- **During playback** requires a selected player. Playback state triggers the visualizer. The player supplies no audio. **Music only** filters by media type or artist and music app metadata.
- **Pixoo microphone · 12** uses the built-in microphone and firmware presets. Select a tile and optionally attach previews. These effects always respond to the room near the Pixoo, even during remote playback.
- **Studio animations · 7** includes K.I.T.T. and supports three colors per design. **Reset colors** restores the original palette. Select **Use panel microphone** for real sound response, or leave it off for independent animation.

### Live Studio animations

Open Home Assistant over HTTPS in a browser with microphone access. Select **Studio animations · 7 → K.I.T.T.**, enable **Use panel microphone**, save, then press **Start microphone** and allow access. Watch the meter and use **Test on Pixoo · 5s**. Only the red bars respond in K.I.T.T. The other six designs respond through height, amplitude, radius or density.

The panel uses the phone or computer microphone. The Pixoo Bluetooth integration does not expose its built-in microphone level. The panel computes relative loudness locally and sends only a number from 0 to 100 to Home Assistant. Pixoo Studio does not record audio or save readings. **Stop microphone**, hiding the tab or leaving the panel stops capture. Start it manually on each visit. Live effects skip their turn when input stops. Bluetooth and network latency affect timing.

![Playback animation previews](pixoo-motion.png)

## Notifications

### Doorbell

1. Enable **Automatic**, then select **+ Add notification → Trigger → Doorbell press**.
2. In **Notification source**, select a press binary sensor, ring event or automation. For Tapo, look for Doorbell Press on the paired doorbell or chime. Motion detection and the hub alarm are different signals. If several event types share an entity, choose the ring type explicitly.
3. Keep **Interrupt rotation** enabled. The default bell and DOOR label can be customized. **In rotation** starts at Off for this trigger. Choose After trigger to repeat it.
4. Save, try **Test on Pixoo**, then press the physical button. The test only checks display output.

**Text effect** and **Icon effect** work independently. Choose **Steady**, **Blink**, **Alternate colors** or **Blink + colors**. Existing rules stay steady until you change them. For a readable alert, leave the bell steady and blink the DOOR label in two colors. The first color comes from **Text color** or the original icon. To choose a different first icon color, enable **Single icon color**.

Choose a **Step interval** of 0.5, 0.75 or 1 second. **Preview effect** shows four steps in the panel. **Test on Pixoo** uses the actual display style. Animated alerts run for at least one effect cycle and finish with the original colors visible. The same effect applies to repeats in rotation. Bluetooth timing may vary.

If no press entity is available, choose an enabled automation dedicated to doorbell presses. Pixoo Studio watches its last_triggered attribute. Every execution, including a manual run or another trigger, can display a notification. A blocked condition can prevent the notification. Simply enabling or disabling the automation does not count.

For direct sources the rule responds to an off-to-on transition or a fresh event timestamp. It ignores repeated timestamps and restored events older than 30 seconds. Delivery depends on Home Assistant receiving the press and the Bluetooth link. Quiet hours, pause and display off still apply. The hub alone may not expose an individual press entity.

**In rotation** includes notices at the end of each pass in Rotation mode, independently of **Interrupt rotation**. Each appearance uses the current entity value, icon, style and duration. Quiet hours and disabled rules are respected.

- **Auto** repeats increasing counters while above zero, on/off alerts while on and matching states while matched. Other triggers repeat for 15 minutes by default.
- **Above zero** hides zero and negative values. **After trigger** repeats for 1–1440 minutes after the latest matching event. This temporary history resets on save or restart.
- **Always** includes any available value. **Off** keeps only event notifications.


Open **Notifications** above the rotation. Enable **Automatic**, select a display and save. These are temporary notices triggered by entity state changes. They run independently of your slots.

### Unread mail

![Simulated Pixoo display showing a mail icon and 42 unread messages](pixoo-mail.png)

1. Choose **+ Add notification**. Under **Icon**, select Gmail, Mail or your own design.
2. In **Notification source**, search for **Messages** and select the IMAP sensor that counts unread inbox messages. Check that the sensor value matches your inbox.
3. Use **Value increases**, **Show counter** and **Interrupt rotation**. The default duration is eight seconds.
4. Choose **Test on Pixoo** to show the current count, then **Save** to enable the rule. If the test command is unavailable after updating, restart Home Assistant and refresh the panel.

The icon sits at the top left and the current unread total sits at the bottom right. The number is the total, not the change. The display fits four digits and uses 999+ above 9999. The rule reads the entity state only. It needs no mailbox credentials, message bodies, subjects or sender addresses. A message marked unread can trigger the same alert. A new message may go unnoticed if the total does not increase between updates.

### Any Home Assistant entity

Create a separate rule for each source. Pick a built-in icon, **Upload icon** (PNG, JPEG or WebP up to 12 MB), **Draw icon** or **Edit icon**. The 16 × 10 designer supports touch, undo and fill. Uploads are resized locally and aligned to the top left. Use **Single icon color** to tint the whole icon or keep its original colors. Disable **Show counter** to show a four-character label or leave the label empty for an icon alone.

| Example | Choose a source from your installation | Trigger |
| --- | --- | --- |
| NAS | Disk warning binary sensor | Turns on |
| Transmission | Completed downloads count | Value increases |
| Radarr or Sonarr | Queue count | Value decreases |
| Device activity | Status entity | Changes to… with an exact state such as idle |

These examples depend on the entities your integrations provide. A smaller queue can also mean a canceled download. **State changes** covers any new valid state. Startup, unavailable values and attribute-only changes are ignored.

**Interrupt rotation** requests immediate display. Otherwise the notice waits for a slot boundary. Existing priority alarms take precedence. Repeated pending changes from one rule merge into a single notice with the latest value. Pending notices expire after ten minutes. Rotation resumes at the next slot. **Quiet hours** use the Home Assistant time zone and can span midnight. Equal times disable the quiet interval. Tests bypass quiet hours and do not save edits. Paused and sleeping displays stay paused until you resume.

## Priority alerts

Under **Device, weather & priority sensors**, choose up to four binary sensors and give each a short label. For example, use `DOOR` for an open door. Enable **Priority alerts** and **Automatic**, then save.

While a selected sensor is on, a red **ALRT** screen takes priority. Multiple active alerts take turns at roughly eight-second intervals. Normal rotation resumes when they clear. Use the display as a visual reminder alongside any required alarms.

## Upgrading from a manual installation

1. Back up Home Assistant. Pause **Automatic** and save. Keep hass-divoom and the existing YAML for the first restart.
2. Move the old `custom_components/pixoo_studio` directory outside `custom_components` as a backup. Install from Marketplace before restarting. If installation fails, restore the previous directory first.
3. Verify the imported entry under **Settings → Devices & services**. The integration reuses the existing local storage for slots and cities. Leave `.storage` untouched.
4. Confirm the display and weather source. Reselect any priority sensors. Enable external lookups if your saved rotation needs them. Turn on **Automatic** and save.
5. After verifying the imported entry, you can remove the old `pixoo_studio: {}` YAML entry. The existing Lovelace card can still be used. Disable old automations that send competing commands to the display.

Future published releases appear under **Settings → Updates**. Restart when prompted. Restore your backup if you need to roll back the initial migration.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| No display listed | Verify the Divoom integration is enabled, test `divoom.clock`, then reopen the panel. |
| Clock appears instead of data | Check the display mode, enabled slots and entity availability. The native clock is the fallback when the rotation has nothing usable to show. |
| Weather shows `?`, missing temperatures or skips a slot | Check the weather entity, daily forecast support and the external lookup setting for remote locations. |
| City search is unavailable | Enable **Allow external lookups**, save and retry the search. |
| A label disappears | Weather and Days designs use the label area. Choose Time or Time + seconds for a labeled clock. |
| Changes from another tab prevent saving | Reload the panel to load the latest settings before editing again. |

## Privacy and data sources

Slots, resized countdown images, display selection and preferences are stored in Home Assistant. Choose readings that everyone near the display may see. The repository contains no household entity list.

**Allow external lookups** is off by default. When enabled, city searches send the query to [Open-Meteo](https://open-meteo.com/), using [GeoNames](https://www.geonames.org/) data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). External forecasts send coordinates rounded to two decimal places. IP location requests expose the Home Assistant server’s public IP to [GeoJS](https://www.geojs.io/). Review provider terms before commercial use.

Pixoo Studio is an independent community project. Version 1.0.0 has been tested with a browser and simulated services. Verification on a live Home Assistant installation and physical Pixoo is pending.
