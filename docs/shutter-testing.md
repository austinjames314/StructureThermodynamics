# Shutter emissivity: change and test plan

Branch: `fix/shutter-face-emissivity`, based on upstream `83cdc93`.

## Behaviour

The existing upstream shutter registration is retained. An open or incomplete
shutter window uses Glass emissivity 0.8 on both sides. A completed, closed
shutter uses Steel emissivity 0.1 on its local +Z face and Glass emissivity 0.8
on its opposite face. Conductivity remains Glass (2). The controller and
connector panels retain Composite properties. The physical +Z face sign still
needs confirmation in the game; the save observations support that convention.

The graph now selects the actual wall panel for its face's surface properties
and through-panel conduction, rather than applying the first panel's properties
to all panels grouped in a cell. This is necessary for mixed panels. Existing
sideways conduction approximations are not redesigned by this patch.

Shutter orientation and Open state are captured before the graph worker starts.
The existing periodic graph rebuild updates state changes (nominally a few
seconds). No new per-frame rebuild or global change to Glass is introduced.

F8 retains its existing rebuild/debug behaviour and additionally prints each
shutter's position, effective closed/completed state, local +Z world normal and
the two face emissivities. Open/incomplete should print 0.8/0.8; closed/completed
should print 0.1/0.8. F3 opens the game's console to read messages. The F8 line
confirms lookup/orientation inputs; it does not independently prove that the
physical model face or every live thermal path is correct.

## Automated graph regression checks

Run with Python 3 and .NET 8 SDK:

```text
python tests/run-shutter-graph-tests.py
```

The runner extracts the production graph-building methods unchanged and compiles
them with the actual `ThermalConstants.cs`. Minimal game stubs provide placements,
states and rooms, so it does not require Unity native libraries. Generated files
stay under ignored `tests/obj/`.

Covered cases:

- All six cardinal mounting directions, open and closed.
- Both faces of a panel; unchanged Glass bulk resistance.
- Incomplete construction with Open=false still uses Glass on both sides.
- Mixed shutter/controller panels with reversed collection order.
- Facing plain/shutter windows and adjacent cells in both construction orders.
- Open -> closed -> open followed by production graph rebuilds.
- Ordinary Glass, Composite, Steel and controller-panel emissivities.
- Four-panel arrangement corresponding to the user's Mars3 save: inside plain
  window plus controller, outside shutter window plus flat steel wall. The
  controller is in the adjacent frame cell, not part of the shutter window.

Initial result: 100 assertions passed. The stubs do not test physical mesh
orientation, real controller connectivity, Unity scheduling or persistence.

## Build without changing installed mods

Upstream's project has an `AfterBuild` target that deletes/copies an installed
mod folder. Avoid running that deployment target for an experimental build.
Our local build wrapper under `research/shutter-build/`, outside this repository,
links these scripts and compiles against the installed game without deployment.
Its existing unused-variable warning in the upstream exception handler is
unrelated to this patch. No binary or game reference assemblies belong in the PR.

## In-game checks before a PR

1. Back up the test save and retain the previous working DLL. Use a copy of the
   save for the experiment. Exit the game before replacing any loaded DLL.
   Enable exactly one Structure Thermodynamics build; never enable the original
   Workshop/local build and this test build together.
2. Load the four-panel test assembly and operate its connected controller. Confirm
   that the actual shutter moves, and inspect both sides. A controller's Open
   state is not a substitute for the individual window's actual state.
3. Close it, wait at least one periodic rebuild, then press F8 and read the
   console. For the saved outside shutter (yaw 180), local +Z should point world
   -Z, physically toward the metal shutter. The window's opposite surface stays
   Glass. Rotate the window 180 degrees and confirm the covered face reverses.
4. Repeat with several shutters, including opposite orientations and independent
   controller groups. One group's operation must not change unrelated windows
   or the Composite controller panels' properties. Check a partly built shutter.
5. Test automatic updates separately: change state and observe thermal behaviour
   after several seconds WITHOUT F8. Manual rebuild success alone cannot show
   that the periodic update path works.
6. Establish a stable warm-room/cold-outside gradient in two otherwise identical
   small airtight test rooms. Use the same gas inventory, temperature and wall
   geometry, preferably a single unbacked test window per room initially. Turn
   off heaters/coolers, or compare measured heater power at the same temperature.
   Alternate which room has its shutter closed. Compare heat-loss rates over a
   suitable interval; do not compare unequal starting temperatures or sunlight.
   The metal face exposed to the cold exterior should reduce room heat loss.
7. Repeat with the shutter facing inward and with your double-panel assembly.
   Do not expect an eightfold reduction in whole-room heat loss: only one
   surface's radiation resistance changes; bulk and gas transfer still act.
   Reversed gradients and rooms on both sides should select the same physical
   covered face, rather than whichever side is hotter or marked exterior.
8. Save/reload with the shutter open and closed. Confirm correct properties return
   without rebuilding the panel. Watch the console/log for graph exceptions.

Record the installed test DLL hash, room conditions, orientation, Open state,
diagnostic values and measured heat-loss changes. The source build and automated
checks are complete; physical face sign, live state latency and room heat-loss
behaviour remain pending until these game tests pass.
