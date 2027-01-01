<p align="center"><img src="https://raw.githubusercontent.com/mb26-dev/ha-quiet-home/main/images/logo.png" width="128" alt="Quiet Home logo"></p>

<h1 align="center">Quiet Home for Home Assistant</h1>

<p align="center">
<a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Default-41BDF5.svg" alt="HACS Default"></a>
<a href="https://github.com/mb26-dev/ha-quiet-home/releases"><img src="https://raw.githubusercontent.com/mb26-dev/ha-quiet-home/main/.github/badge-release.svg" alt="Release v0.3.0"></a>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green" alt="License MIT"></a>
<a href="https://ko-fi.com/mb26dev"><img src="https://img.shields.io/badge/Ko--fi-support-FF5E5B?logo=ko-fi&logoColor=white" alt="Ko-fi"></a>
</p>

Your Samsung TV as a device in Home Assistant. Works with TVs running [Quiet Home](https://github.com/mb26-dev/quiet-tizen-glasshouse), the home screen replacement for Samsung Tizen TVs.

## 📸 Screenshots

### In Home Assistant

| Controls | Diagnostics |
|---|---|
| <img src="https://raw.githubusercontent.com/mb26-dev/ha-quiet-home/main/images/controls.png" width="520" alt="Controls"> | <img src="https://raw.githubusercontent.com/mb26-dev/ha-quiet-home/main/images/diagnostics.png" width="300" alt="Diagnostics"> |

### On the TV

Quiet Home turns the Samsung home screen into a Home Assistant dashboard. This integration is the Home Assistant side of it.

<img src="https://raw.githubusercontent.com/mb26-dev/quiet-tizen-glasshouse/main/images/dashboard-2026-12.jpg" width="860" alt="TV dashboard">

| Question from Home Assistant, answered with the remote | Screensaver |
|---|---|
| <img src="https://raw.githubusercontent.com/mb26-dev/ha-quiet-home/main/images/tv-question.jpg" width="420" alt="Question on the TV"> | <img src="https://raw.githubusercontent.com/mb26-dev/quiet-tizen-glasshouse/main/images/screensaver.jpg" width="420" alt="Screensaver"> |

| Phone web page | |
|---|---|
| <img src="https://raw.githubusercontent.com/mb26-dev/quiet-tizen-glasshouse/main/images/web-phone-2026-12b.jpg" width="260" alt="Phone web page"> | Dashboard with live data from Home Assistant, doorbell camera popup, questions with answers, quick controls for lights and AC over any input, sleep timer, photo screensaver and a phone web page with remote, apps and metrics. More in the [Quiet Home repo](https://github.com/mb26-dev/quiet-tizen-glasshouse). |

## What you get

- **Sensors:** what is on screen (Quiet Home or which HDMI input), processor use and each CPU core with its clock, system load, memory, swap, storage used and free, Wi-Fi signal, chip temperature, apps in memory, Quiet Home memory, sleep timer, last boot.
- **Binary sensors:** Quiet Home in front, screensaver running, the TV's link to Home Assistant, Home Assistant events live, and **Firmware update downloaded**.
- **Controls:** input select (Quiet Home and your HDMI devices, hidden inputs left out), background (time of day, my photo, my photos in rotation, black), screensaver delay (2 to 30 min or off), evening dimming switch, sleep timer (30 to 120 min), volume and brightness sliders.
- **Buttons:** show Quiet Home, start the screensaver, show the cameras, quick controls, test doorbell, test question, test popup, reload the dashboard, restart Quiet Home.
- **Service `quiet_home.notify`:** a popup over whatever is on screen, also over HDMI inputs and apps.
- **Service `quiet_home.ask`:** a question with up to three answers. Answer with OK on the remote or on the phone page; Home Assistant gets the event `quiet_home_answer`.
- **Service `quiet_home.show_camera`:** a live camera picture over everything, for example when the doorbell rings (a go2rtc stream or a `camera.` entity).

### Firmware guard

A rooted TV loses root and Quiet Home when it installs a Samsung firmware update. `binary_sensor.<tv>_firmware_update_downloaded` turns on as soon as the TV has downloaded one on its own, so you can react before it is installed:

```yaml
triggers:
  - trigger: state
    entity_id: binary_sensor.samsung_tv_firmware_update_downloaded
    to: "on"
actions:
  - action: notify.mobile_app_your_phone
    data:
      title: Samsung TV downloaded a firmware update
      message: Do not install it, it would remove root and Quiet Home.
```

```yaml
action: quiet_home.notify
data:
  title: Doorbell
  message: Someone is at the door
  color: "#e8c04a"
  duration: 20
```

```yaml
# ask, then react to the answer
action: quiet_home.ask
data:
  id: laundry_light
  title: Laundry is done
  message: Turn on the bathroom light?
  actions:
    - id: "yes"
      title: "Yes"
    - id: "no"
      title: "No"
---
triggers:
  - trigger: event
    event_type: quiet_home_answer
    event_data:
      id: laundry_light
      action: "yes"
actions:
  - action: light.turn_on
    target:
      entity_id: light.bathroom
```

```yaml
action: quiet_home.show_camera
data:
  camera: front_door
  title: Doorbell
  duration: 30
```

## Requirements

- A Samsung TV with Quiet Home (needs root once during install). Newer Samsung TVs (Tizen 7 and later) are supported by Quiet Tizen directly; Tizen 6.x models use an adapted branch. See [which Quiet Tizen to start from](https://github.com/mb26-dev/quiet-tizen-glasshouse#which-quiet-tizen-to-start-from).
- `lan_key` set in the TV's `quiet-home-ha.json` (at least 16 characters). Quiet Home then listens on port 8140.
- Home Assistant must reach the TV on that port. If the TV sits in its own network, allow Home Assistant → TV:8140 in your firewall.

## Testers wanted

Quiet Home is tested on a Samsung UA75BU8100 (2022, Tizen 6.5), the hard case that needed its own port. Newer Samsung TVs are supported by Quiet Tizen directly and should be the easier way in, but I can only test on what I have. If you try it on another model, please open an issue with your model, Tizen version and what worked or did not.

| Model | Year | Tizen | Status |
|---|---|---|---|
| UA75BU8100 | 2022 | 6.5 | works |

## Installation

### HACS (recommended)

[![Open your Home Assistant instance and open this repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=mb26-dev&repository=ha-quiet-home&category=integration)

1. Open **HACS** in Home Assistant, search for **Quiet Home** and install it.
2. Restart Home Assistant.
3. **Settings → Devices & services → Add integration → Quiet Home**, enter the TV address and the LAN key.

<details>
<summary>Not showing up in HACS yet? Add it as a custom repository</summary>

1. HACS → ⋮ → **Custom repositories** → add `https://github.com/mb26-dev/ha-quiet-home`, type **Integration**.
2. Install **Quiet Home** and restart Home Assistant.

</details>

### Manual

Copy `custom_components/quiet_home` into your `config/custom_components/` folder and restart Home Assistant.

## Notes

- While the TV is off or asleep the entities are unavailable, they come back on their own.
- Volume and brightness are set through Quiet Home directly. For remote keys and power use Home Assistant's own Samsung Smart TV integration next to this one.

## Credits

Thanks to the projects behind this:

- [Glasshouse](https://github.com/rorygallagher2024/glasshouse) by Rory Gallagher, whose LG TV integration inspired the TV as a Home Assistant device.
- [Quiet Tizen](https://github.com/jss8649/quiet-tizen) and [Opt-quiet-tizen](https://github.com/minicmExtreme9/Opt-quiet-tizen), the Samsung launcher Quiet Home is built on.
- [Lumen](https://github.com/itsjustdeepred/lumen) for ideas on the TV side.

## License

MIT
