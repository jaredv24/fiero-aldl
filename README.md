# Fiero ALDL Reader

A Mac diagnostic app for your cars. It reads live engine data from:

- **Any 1996+ car (OBD-II)** through an ELM327-compatible USB adapter such as the **OBDLink SX**,
  with researched normal values for each car (built in: **2002 Pontiac Grand Prix GTP 3.8
  supercharged**; add others with Claude).
- The **1985-88 Pontiac Fiero 2.8 V6** (GM OBD1, 160 baud ALDL, ECM 1227170) through a USB ALDL
  cable or a DIY Arduino interface.

It shows a live dashboard and chart, reads and clears trouble codes, checks emissions readiness,
runs guided tests, flags readings outside the car's normal range, logs to CSV, and can ask Claude
for a diagnosis.

> **Status:** tested against simulated cars built to the GM and SAE specifications (including the
> real OBD driver talking to a simulated adapter). Not yet tested on a real car.

## The Mac app

**Fiero ALDL.app** puts everything in one window:

- **Connect to:** USB ALDL cable, the Arduino interface, or a demo with a fake hunting idle
- **Check cable…** finds the settings your cable needs (key ON) and saves them
- **Dashboard:** big live readouts for RPM, IAC, MAP, O2, trims, coolant, spark, EGR and more,
  plus the ECM's **trouble codes** and status (closed/open loop, Park/Neutral, A/C), all
  decoded from GM's Fiero V6 data stream spec
- **Chart:** the last 60 seconds of any three values, stacked, for watching the idle hunt
- **Tests:** ten guided tests with step-by-step instructions and a countdown, each ending in
  PASS / WATCH / FAIL with the numbers behind it (see below). Results are saved to
  **Documents → Fiero ALDL → tests**, and you can ask Claude about any result.
- **Analysis:** flags readings out of the normal range in plain language (idle hunting,
  RPM near stall, IAC shut or maxed out, TPS off, lean/rich O2, fuel trims, open loop when
  warm, A/C load, charging voltage, a dead coolant sensor, ECM trouble codes, diagnostic
  mode left on) with what usually causes each one. Works live
  (last 30 s) or on a saved log. Limits are typical GM ranges of the era, not factory Fiero
  specs, so treat findings as where to look, not a diagnosis.
- **Ask Claude:** sends a summary of your readings (live, or a saved log) to Claude and
  shows its diagnosis, with follow-up questions in the same conversation (see below)
- **Raw bytes:** every byte the ECM sends, with what each one is; you can reassign bytes
  if something ever looks wrong
- **Record:** saves a CSV log plus a raw capture you can send to Claude

Your logs, byte layout (`my_layout.json`) and cable settings are kept in
**Documents → Fiero ALDL**.

### OBD-II cars (Grand Prix and other 1996+ cars)

1. Plug the **OBDLink SX** into the car's diagnostic port (under the dash) and into the Mac.
2. Under **Vehicles…**, pick your car (or research it with Claude), then choose **OBD-II adapter
   (OBDLink)** and click **Connect** with the key ON.
3. The dashboard fills with whatever readings the car supports, each with its normal range.

The **Codes** tab reads stored, pending and permanent trouble codes (with descriptions and this
car's known-problem hints), the freeze frame, the VIN and the **readiness monitors** with an
emissions-inspection verdict. **Clear codes** asks for confirmation first, because clearing also
resets the readiness monitors.

OBD-II guided tests: key-on baseline, throttle sweep, warm-up and thermostat, idle quality, stall
catcher, **2500 rpm hold (vacuum leak vs fuel delivery, per bank)**, **catalyst check** (front vs
rear O2), charging, and road test. Try them all with **Demo: Grand Prix**, a simulated GTP with a
small vacuum leak and stored P0171/P0174.

### Vehicles and vehicle profiles

A **vehicle profile** is a file with one car's researched normal values (each with its sources
and how solid it is), known problems, its OBD protocol and, optionally, maker-specific data
codes. Click **Vehicles…** to see them. Built in: the 1985-88 Fiero 2.8 V6 and the 2002 Grand
Prix GTP 3.8 supercharged. To add another car:

- **Research a vehicle with Claude…**: enter the year, make, model and engine; Claude searches
  the web and builds the profile (uses your API key, usually under $2).
- **Copy research request for Claude chat…**: paste it into claude.ai with web search on, then
  **Paste a profile from Claude…** to import the reply.
- **Import a profile file…**: for a profile someone shared with you.

Every profile is checked before it's used: values must be numbers in a sensible order, every
non-estimate needs source links, and data-code formulas may only use simple arithmetic.
Imported profiles are kept in **Documents → Fiero ALDL → vehicles**.

### Guided tests

| Test | When | What it checks |
|---|---|---|
| Key-on baseline | Engine off | MAP (atmospheric pressure, saved for later), closed TPS, battery, cold sensor agreement, trouble codes |
| Cold-start sensor match | Engine off, sat 6+ h | Coolant and intake air sensors read the same outside temperature |
| Throttle sensor sweep | Engine off | TPS rises and falls smoothly with the pedal; catches dropouts from a worn sensor |
| Warm-up and thermostat | Cold start, idling | Warm-up rate, time to closed loop, where the temperature levels off |
| Idle quality | Warm idle | Stability, the hunt's rhythm, what moves first, IAC, fuel correction, O2 switching |
| Idle load response | Warm idle | Sag when adding A/C, steering and Drive |
| Stall catcher | Idling or driving | Stops itself at a stall and explains the last 20 seconds |
| 2000 rpm hold | 2000–2500 rpm | Lean only at idle = vacuum leak; lean at both = fuel delivery; O2 switching speed |
| Charging system | 2000 rpm with loads | Alternator output |
| Road test | Driving | Codes, speed signal, gears, spark pulled for knock, EGR use, fuel trims at cruise |

Every test also works in **Demo** mode, where the simulated engine acts out each step.

### Normal values and calculations

The Fiero's vehicle profile (`python/profiles/fiero-1985-88-2-8-v6.json`) holds the researched
normal ranges for this engine, each with its source and how solid it is (GM chart value, GM figure for this era, Fiero owner
reports, or the app's own estimate where nothing was published). The dashboard shows each
reading's normal range, and the Analysis tab, the tests and Ask Claude all judge against it.

The Analysis tab also shows values **calculated from the data**: the exact O2 switch rate (from
the ECM's own counter, so it isn't limited by the slow 1.5 s frames), total fuel correction, the
RPM hunt's period and regularity, which reading moves first, manifold pressure as a share of
atmosphere, relative airflow and fuel-flow indexes, gears in use, warm-up rate, spark pulled for
knock, and one-frame sensor glitches that point to bad wiring.

### Finding the problem: vacuum, leak hunt, checks, history

- **Vacuum (est.)**: a dashboard tile and chart line worked out from the MAP sensor. On OBD-II
  cars it's barometric pressure minus MAP (negative numbers are supercharger boost). On the
  Fiero it's an estimate from MAP volts against the key-on engine-off reading. The Analysis tab
  reads the warm-idle pattern like a vacuum gauge: steady 17–21 inHg (general rule, at sea
  level), low and steady, drifting with the idle hunt, or flickering.
- **Leak hunt** tab: with the engine idling warm, spray one spot at a time with carb cleaner or
  unlit propane and press **I sprayed here**. The app compares the seconds after each spray with
  the seconds before it (O2 going rich, the computer pulling fuel, the idle changing) and ranks
  the spots. Each demo car has one leaky spot to find.
- **Compare before/after…** (Analysis tab): pick a log from before a repair and one from after.
  Both are boiled down to warm-idle numbers (idle swing, lowest RPM, IAC, trims, vacuum, O2
  switching, stalls) and marked better, worse or about the same.
- **Checks** tab: record readings you take with tools (fuel pressure, timing, compression,
  vacuum gauge, battery and charging voltage, notes about repairs). Each is compared with the
  vehicle profile's normal or a labeled general rule and saved per vehicle.
- **History** tab: every guided test and check for the car, with results that changed and
  numbers that moved over time.
- **Stalls** tab: always on while connected. The app keeps the last 30 seconds, and when the
  engine dies it saves that window and labels the death: *reference lost* (RPM gone in one
  reading while there's still vacuum: ignition pickup or module), *lean then died* (O2 lean
  and the computer adding fuel before RPM fell: fuel delivery), *power dropout* (data gap or
  voltage dip: computer power or grounds) or *slow sag* (air or idle control). Open a capture
  in Analysis or ask Claude about it. The Fiero demo can die each way.
- **Save report**: one HTML page with charts, findings, codes, test results, leak hunt,
  comparison, history and Claude's answers. Open it in a browser, print it or send it.

### PID explorer (OBD-II, GM extras)

GM computers answer maker-specific "mode 22" PIDs that generic OBD-II doesn't cover. The
**PID explorer** tab scans a range of them (read requests only, nothing is written), then
watches the ones that answer while you do things (rev the engine, switch on the A/C) and
reports what each seems to be: which standard reading it moves with and a formula to convert
it, or which action flips it. **Add selected to vehicle profile…** saves it to your copy of the
profile so it shows on the Dashboard. These are leads, not factory definitions: check them
against GM's scan tool data list when you can. The Grand Prix demo answers four made-up PIDs.

### Ask Claude (optional)

The **Ask Claude** tab sends Claude (model `claude-opus-5-5`) a compact summary of the data:
min/median/max of each value, a time series (up to 240 rows), trouble codes, ECM status flags
and the Analysis findings. The answer streams in; ask follow-ups below it.

- **Needs your own Anthropic API key**: create one at console.anthropic.com → API keys, then
  click **API key…** in the tab. The key is stored in the **macOS Keychain**, not in a file.
  (An `ANTHROPIC_API_KEY` environment variable also works.)
- **Billed to that key**, separately from any Claude subscription. Each answer shows its rough
  cost; a question about a minute of data is usually a few cents.
- **Nothing is sent** until you click a button, and only engine data is sent.
- Claude works as a diagnostic partner: while answering it can look things up in the app (live
  readings, codes, guided tests, checks, history, leak hunt) and start a guided test for you to
  run at the car. It can't clear codes or change anything on the car. The lookups it makes
  show in the chat.
- Claude can be wrong. Treat its answer like advice from a knowledgeable friend: verify before
  buying parts.

### Download and first open

1. Open the **[Releases page](https://github.com/jaredv24/fiero-aldl/releases/latest)** and
   download the zip for your Mac: **apple-silicon** for M1 and newer, **intel** for older
   Macs ( → About This Mac shows which you have).
2. Double-click the zip, then drag **Fiero ALDL** into **Applications**.
3. The app isn't signed by Apple, so macOS blocks it the first time. The surest fix: open
   **Terminal** and run
   `xattr -dr com.apple.quarantine "/Applications/Fiero ALDL.app"`, then open the app normally.
   (Alternatively: double-click it, click **Done**, then **System Settings → Privacy & Security →
   Open Anyway**. If macOS keeps saying it's verifying, use the Terminal command.)

To run it from source instead: `python fiero_app.py` in the `python` folder
(needs `pip install -r requirements.txt`).

## Website

`website/` is a one-page site with a live in-browser demo of the app (simulated data). It's
published with GitHub Pages at **https://jaredv24.github.io/fiero-aldl/** by
`.github/workflows/pages.yml`; every push to `main` that changes `website/` redeploys it.

## Folder layout

| Path | What it is |
|---|---|
| `arduino/aldl160/` | Arduino sketch (`aldl160.ino`) and the decoder (`aldl_decoder.h`) |
| `arduino/test/` | PC test for the decoder |
| `python/fiero_app.py` | The desktop app (window, dashboard, chart, raw bytes, recording) |
| `.github/workflows/build-mac-app.yml` | Builds `Fiero ALDL.app` on GitHub's Macs |
| `python/analysis.py` | The checks behind the Analysis tab |
| `python/derived.py` | Values calculated from the data (O2 switch rate, hunt period, lead/lag, …) |
| `python/guided_tests.py` | The guided tests and their pass/watch/fail rules |
| `python/profiles/` | Built-in vehicle profiles (Fiero 2.8 V6, 2002 Grand Prix GTP) |
| `python/vehicle_profile.py` | Vehicle profile format, checker, import and Claude research |
| `python/obd.py`, `python/elm327.py` | OBD-II decoding and the ELM327/OBDLink adapter driver |
| `python/obd_source.py`, `python/elm_sim.py` | OBD-II live data source; simulated Grand Prix adapter |
| `python/obd_analysis.py`, `python/obd_tests.py` | OBD-II checks and guided tests |
| `python/claude_assistant.py` | The Ask Claude tab's data summary and Claude API calls |
| `python/aldl_logger.py` | Command-line dashboard, logger, raw-byte viewer, signal checker |
| `python/aldl160.py` | 160 baud decoding for USB cables (`--cable`) |
| `python/cable_check.py` | Tests a USB cable and finds the settings that work |
| `run_mac.command` | Double-click menu for the Mac |
| `python/definitions/1227170_fiero_v6.json` | Fiero 2.8 V6 byte layout from GM data stream A29 (also used by the demo) |
| `website/` | Landing page with a live demo, published with GitHub Pages |
| `WIRING.md` | Parts list, circuit, and safety checks |

## On a Mac without the app (command line)

Double-click **`run_mac.command`** and pick from the menu. The first run sets itself up
(needs internet), and it finds the Arduino's port automatically. Logs go in the `logs` folder.

- If macOS says it can't open the file, right-click it → **Open** → **Open**.
- Python 3: if it isn't installed, macOS offers to install it the first time, or get it
  from [python.org](https://www.python.org/downloads/).
- Official Arduino boards need no driver. Some cheap clone boards use a CH340 USB chip that
  may need a driver from the chip maker.
- Ports on a Mac look like `/dev/cu.usbmodem1101` or `/dev/cu.usbserial-110`. Use the
  `/dev/cu.` one, not `/dev/tty.`. `--port auto` does this for you.

### Using it with Claude

Install the **Claude desktop app** and use **Claude Code** in it, opened on this `fiero-aldl`
folder, with the Arduino plugged into the Mac. Claude can then run the logger itself, read the
live data, check the readings, and analyse your idle logs. The Claude phone app and
claude.ai in a browser can't reach USB devices, but you can upload the CSV/TXT files from
`logs` there for analysis.

## Using a USB ALDL cable (no Arduino)

Buy a cable that says it supports **160 baud on pin E** (e.g. Red Devil River's GM 12-pin
ALDL to USB cable). Many "ALDL USB" cables only do 8192 baud and won't read a Fiero.

1. Plug the cable into the ALDL socket and the Mac. If it has a 10k switch, turn it **on**
   (GM's spec has the Fiero send data in 10K mode). Key **ON** (engine off is fine).
2. Double-click `run_mac.command` → **2) Check the cable**. It listens at a few speeds,
   tries both signal polarities, and reports **SUCCESS** with the settings it saved, or what to
   try next. It should find 25-byte frames.
3. Then use **4) Live dashboard + record a log** to diagnose the idle (or **3) Raw bytes**
   to see every byte).

From a terminal it's the same:

```bash
python cable_check.py
```

```bash
python aldl_logger.py --cable --mode raw
```

**How it works and its limits:** the cable is read at 4800 baud, so every ECM pulse arrives
as one serial byte whose zero bits show how long the pulse was (4800 rather than 2400 so
GM's shortest 0.2 ms pulses aren't missed). This was tested with a
simulated serial chip, not a real cable yet. Cables that pass the signal straight through
(the usual design) work in simulation. Cables that invert the signal are **experimental**:
short pulses can be missed. Either way, the check saves everything it received in `logs/`.
If it doesn't report SUCCESS, send that file to Claude to adapt the decoder to your cable.

## 1. Try the software with no car

Install [Python 3](https://www.python.org/downloads/), then in the `python` folder:

```bash
pip install -r requirements.txt
```

```bash
python aldl_logger.py --simulate
```

You'll see a fake hunting idle: RPM falling and the IAC opening to catch it. Ctrl+C stops.

## 2. Build the interface (Arduino route only)

Follow **[WIRING.md](WIRING.md)**. It's an Arduino, two resistors and a zener diode.
Do the multimeter safety checks first.

## 3. Load the Arduino sketch

1. Install the [Arduino IDE](https://www.arduino.cc/en/software).
2. Open `arduino/aldl160/aldl160.ino` (keep `aldl_decoder.h` in the same folder).
3. Pick your board and port, then **Upload**.
4. Close the IDE's Serial Monitor before running the Python program (only one can use the port).

Find the port:

```bash
python aldl_logger.py --list-ports
```

## 4. Check the signal (key on)

```bash
python aldl_logger.py --port auto --mode pulses
```

`--port auto` finds the Arduino. If it picks wrong, give the port instead (e.g. `COM3` on Windows, `/dev/cu.usbmodem1101` on a Mac).
You want each line level to form two tight groups, with a low plus the following high
adding up to about 6250 µs (one bit at 160 baud). See WIRING.md if you see nothing.

Then look at raw frames:

```bash
python aldl_logger.py --port auto --mode raw --capture first_try.txt
```

If no frames show up, try again with `--invert` (the signal's active level is the other
way round), and then with `--lsb`. When it's right, frames arrive about once a second and are
**the same length every time**.

## 5. The byte layout (built in)

The Fiero V6's data layout comes from GM's own **Data Stream A29** specification, which covers
the **2.8L PFI (L44, VIN 9), 1985–88**, ECM 1227170: data on **pin E**, **160 baud**,
**25 bytes** per frame, sent in **10K mode** (10 kΩ across ALDL A–B) or shorted mode. It's in
`python/definitions/1227170_fiero_v6.json` and decodes:

| GM byte | Value | Conversion (GM) |
|---|---|---|
| 4 | IAC position | steps |
| 5 | Coolant temp | °C = N × 0.75 − 40 (shown in °F) |
| 6 | Vehicle speed | mph = N |
| 7 | MAP | volts = N × 0.0196 (GM gives volts, not kPa) |
| 8 | Engine RPM | N × 25 |
| 9 | TPS | volts = N × 0.0196 |
| 10 | Integrator (short-term trim) | 128 = no correction |
| 11 | O2 sensor | mV = N × 4.44 |
| 12–14 | **Trouble codes** 12–55 | one bit per code |
| 15–17 | Status: closed loop, rich/lean, Park/Neutral, A/C, power steering… | bits |
| 18 | Battery | volts = N × 0.1 |
| 19 | Block learn multiplier (long-term trim) | 128 = no correction |
| 20 | O2 cross counter | rolls over 0–255 |
| 21 | Spark advance | degrees = N × 90/256 |
| 22 | EGR duty cycle | % = N / 2.56 |
| 23 | Manifold air temp | GM lookup table (shown in °F) |
| 24–25 | Base pulse width | raw (units not given) |
| 1, 2–3 | Mode word, PROM ID | |

Source: GM's A29 spec, as published in the
[Arduino-ALDL-160-baud project's data stream files](https://github.com/rchipka/Arduino-ALDL-160-baud/tree/master/datastreams)
(`A029.DS`). The app's **Check cable…** confirms your car sends 25-byte frames.

The decoder follows GM's 160 baud timing from the same source (`Aldl.ds`): active-low pulses,
a 0 bit low for 0.2–1.4 ms and a 1 bit low for 2.4–5.7 ms (decided at 1.9 ms), highest bit
first, sync = nine 1s then a 0.

If a value ever looks wrong on your car, the **Raw bytes** tab still lets you reassign bytes;
changes are saved to `Documents/Fiero ALDL/my_layout.json`.

## 6. Diagnose the idle

```bash
python aldl_logger.py --port auto --log idle_cold.csv --capture idle_cold.txt
```

Let it hunt and stall a few times, then do the same warm. Open the CSV in Excel or Google
Sheets and chart RPM, IAC, MAP and O2 against `elapsed_s`. What to look for:

| What you see as RPM drops | Likely meaning |
|---|---|
| IAC very low or zero, RPM still too high/unstable | Extra air: **vacuum leak** or **EGR stuck open** |
| IAC climbing to its max and RPM still falling | Not enough air or fire: dirty throttle body/IAC, fuel, ignition |
| O2 stuck low (<300 mV), trims high | Lean → vacuum leak, low fuel pressure |
| O2 stuck high (>700 mV), trims low | Rich → leaking injector, bad coolant/MAP reading |
| MAP high or jumpy at idle (the Fiero reports MAP in volts) | Vacuum leak, EGR, or MAP sensor/hose |
| TPS not steady and low at closed throttle | TPS fault or misadjustment |
| Coolant reading wrong for the actual temp | Bad coolant sensor |

A `--capture` file can be played back later, or shared:

```bash
python aldl_logger.py --replay idle_cold.txt
```

## Arduino serial commands

You can type these in the Arduino Serial Monitor at 115200 baud:
`p` = pulse mode, `d` = data mode, `i` = invert active level, `b` = swap bit order,
`u` = toggle the internal pull-up.

## Tests

```bash
cd python && python -m unittest test_aldl_logger test_cable test_analysis test_claude_assistant test_derived test_guided_tests test_vehicle_profile test_obd test_vacuum test_compare test_checks test_history test_report test_claude_agent test_pid_explorer test_stall_capture test_gauges -v
```

```bash
cd arduino/test && g++ -std=c++11 -I../aldl160 test_decoder.cpp -o test_decoder && ./test_decoder
```
