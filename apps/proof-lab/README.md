# ProofLab

A bread and pizza dough proofing app for iOS and Android. It keeps the fermentation schedule,
badges you when a stage is up — including overnight in the fridge — scales a formula across
mixer loads for production, and keeps a prototyping log so you can tell why batch 14 was
better than batch 13.

```
apps/proof-lab/
  SPEC.md          the shared domain model, in prose and formulas
  doughcore/       Kotlin/JVM reference implementation — compiles and tests on a plain JDK
  fixtures/        golden values generated from doughcore
  ios/             DoughKit (Swift package) + ProofLab (SwiftUI app) + ProofWidget + Xcode project
  android/         Compose app on top of doughcore
  doughscience/    the bench rig — sensor spec, data contract, experiment protocol
```

## The idea

Every stage's real duration is converted into **equivalent hours at 24 °C** using a
piecewise-Q10 curve. That single number makes a 48-hour fridge retard and a 7-hour bench bulk
directly comparable, and everything else hangs off it: the yeast or levain suggestion, the
warning that you're about to over-ferment, the effect of moving a stage two degrees.

`SPEC.md` has the formulas and the reasoning, including where the model is a defensible
starting point rather than a fact — yeast dosing especially, where real practice varies more
than fivefold between traditions for the same fermentation load.

## What's in it

- **Eighteen dough styles**, twelve of them pizza — Neapolitan, New York, Detroit, Sicilian,
  Roman teglia, contemporary biga, poolish, a semola blend, half whole-grain, and four
  sourdough pizzas on different schedules — plus country sourdough, focaccia, baguette and an
  enriched sandwich loaf.
- **Thirteen fermentation types**: same-day straight, cold ball retard, cold bulk retard,
  Neapolitan direct, poolish, biga, Detroit pan, focaccia cold bulk, three sourdough
  schedules, sourdough country loaf, and a poolish baguette. Every stage's duration and
  temperature is editable, and the leaven suggestion follows.
- **Flour blends** as first-class parameters, with a library of fourteen flours carrying
  typical protein and absorption figures. Blend protein, whole-grain share (which speeds
  fermentation and lightens the dose) and an absorption guide are derived; every ingredient
  list splits flour into one row per component.
- **Scheduling both ways**: forward from a mix time, or backward from "dough on the bench at
  five" — which is the one a kitchen actually needs.
- **Cold-ferment windows**: how long past ready the dough stays usable, alerted at both edges,
  so a tray doesn't quietly go over.
- **Production scaling**: mixer capacity in, number of loads and per-load weights out, plus
  desired dough temperature by the factor method with an ice split when the tap won't do.
- **Starter photos**: put a rubber band or marker line at the top of the starter when you feed
  it, photograph the jar later, and the app reads how far it has climbed and when it will be
  ready. It finds the starter's top, the band and the jar's bottom itself; drag any it gets
  wrong. Past feedings teach it whether your starter runs fast or slow.
- **What it should look like now**: the rise to expect by this point, what to look for, and a
  dough temperature that re-times the stage to the same fermentation when the room isn't what
  the plan assumed.
- **Widgets and tiles**: iOS home and lock screen widgets, an Android home screen widget and a
  Quick Settings tile, each with a live countdown or "Now" when something needs you.
- **Prototyping log**: rate a bake across seven axes, clone it, change one thing, and diff the
  two runs side by side.

## Alerts and badges

Alerts are scheduled ahead of time, because a proofing app that only works while you're
looking at it is not much of a proofing app.

- **iOS** schedules a local notification per stage boundary, each carrying its own precomputed
  cumulative badge number, so the icon count stays correct through an overnight retard with
  the app never running. Notification actions mark a stage done or add fifteen minutes.
- **Android** sets exact alarms (`USE_EXACT_ALARM`, the permission meant for alarm and timer
  apps) and re-arms them after a reboot. Android has no numeric app badge, so the equivalent
  is a grouped notification carrying the count of stages waiting on you; launchers that
  display a number read it from there, and the rest show a dot.

## Building

**Android core** — no SDK needed, just a JDK:

```sh
cd doughcore
gradle test           # 153 tests
gradle writeFixtures  # regenerates ../fixtures/conformance.json
```

**Android app** — needs the Android SDK:

```sh
cd android
./gradlew :app:assembleDebug
./gradlew :app:testDebugUnitTest   # drives the real screens under Robolectric
```

`doughcore` is included as a composite build, so the app and the tests share one source of
truth without publishing anything.

**iOS** — open `ios/ProofLab.xcodeproj` in Xcode 16 or later and run. The project uses
synchronized folders, so new files under `ios/ProofLab/` are picked up without touching the
project file. `DoughKit` is referenced as a local Swift package; its tests run from the same
scheme.

The widgets read the app's files through the app group `group.com.blahmonster.prooflab`, so pick
your team for **both** targets under Signing & Capabilities and let Xcode register the group.

### Changing the name

The name people see is set once per platform: `APP_DISPLAY_NAME` in the Xcode project's build
settings (Debug and Release), and `app_name` in `android/app/src/main/res/values/strings.xml`.
The bundle identifiers are separate, and can't change once the app is in a store.

## Dough Science — measuring instead of assuming

The model's weakest point is that it takes your stage temperatures on trust. `doughscience/` is
the bench rig that fixes that: a dough probe, a rangefinder over an aliquot, and a CSV log.

Both cores already read it. `measuredEquivalentHours()` integrates the temperature curve over
what actually happened rather than what was planned — a walk-in you believe is 4 °C but which
sits at 5.8 °C banks 4.59 equivalent hours in 24 against the 3.76 you scheduled, which is enough
to explain a slack Friday.

There is deliberately **no readiness threshold** anywhere in the code. What counts as "ready" —
in expansion percent, or CO₂ slope, per style — is the output of the experiment, not an input to
it. See `doughscience/RIG.md` for the parts list, the data contract and the protocol.

## Keeping the two platforms honest

The same model is implemented twice, which is exactly the kind of thing that drifts. So
`doughcore` generates `fixtures/conformance.json` — temperature curves, yeast and levain
doses, starter readiness, jar photos, plan fermentation loads, every style's ingredient weights, blend properties, water
temperatures and production splits — and the Swift test suite replays those golden values
through `DoughKit`. If either side changes a constant, a test goes red.

### What has and hasn't been compiled

- **Kotlin core, Swift `DoughKit`**: compile, and their tests pass on Linux.
- **Android app**: compiles, and its tests drive the real screens in a simulated device. It has
  not been run on a phone, where the camera, the widget and the tile still need trying.
- **iOS app and widget**: checked for syntax only. SwiftUI needs Xcode, so expect to fix small
  compile errors on the first build.
- **The line finder** has only seen drawn jars, in many colours, lights and grains. Real photos
  will be harder, which is why every photo shows its lines to be checked.

There is no Live Activity: iOS only lets one move on to the next stage while the app is closed if
a server pushes the update, and this app has no server.
