# Nobody Saw Nothin’: models

The pilot, saucer and refits are modelled by Blender scripts, from Gordon's alien cartoons.

- `alien.py`: the pilot and the saucer
- `refits.py`: the bolt-on part for each upgrade
- `folk.py`: the townspeople, the pilot and the cow
- `kit.py`: shared modelling helpers
- `export.py`: builds the models and writes them into the game page

Rebuild (needs Python 3.13 and `pip install bpy==5.3.1`):

    python export.py ../../public/nobody-saw-nothing/index.html

`faces.py` renders the menu portraits into the page: `python faces.py ../../public/nobody-saw-nothing/index.html`. Run it after changing a character.

## Special nights

Each night has something on in town (`EVENTS` and `WHATS_ON` in the game file): drive-in, county fair, UFO watch party, army camp.
The pictures on the night picker are small renders stored between `/*SHOTS*/` and `/*END SHOTS*/`; redo them if an event changes. `HOTS`, beside them, holds a mask of the people in each picture and where they stand; the menu's monitor (`watchCam`) uses it for the thermal view.

## The Army

Every call that gets through brings a camp into town (`deploy`, `stepCamps`), up to four a night, plus more aircraft. `campSite` looks for open ground. Parachutes, for crews and crates, are made by `silk`.

## Aircraft and the opening

`planes.py` holds the jet (after the "Let's race him" cartoon), scout plane, helicopter, missile, rotors and pilot. In the page, `craft(kind)` puts the pieces together: body, glass, a pilot who turns to watch the saucer, and whatever spins or burns.

The title screen is its own scene (`space`, `stepSpace`), after the "out of the office" cartoon. Everything is placed by screen position so it fits upright and sideways phones. Starting a night flies the ship into Earth first (`G.dive`), except with reduced motion on.

## Towns

`landmarks.py` holds the Washington, D.C. buildings and statues. Columns, windows and railings are only stored as places; the page builds them (`landmark()` in `index.html`). Tanks and missile trucks are at the end of `planes.py`.

`roswell.py` holds the Roswell buildings, the retired airliners, the rocks and the crashed saucer, using the same kit. `herd()` in `index.html` draws many copies of one of them as a single mesh.

`roma.py` holds Rome, built from the same kit; `bay()` cuts one arch in a wall and is what the Colosseum, the aqueduct and the triumphal arch are made of.

`england.py` holds London, the village and Stonehenge.

`egypt.py` holds the pyramids, the Sphinx, the temple and its kings, and the mud-brick houses. Flying tight circles there raises a sandstorm to hide in (`whirl`).

`maya.py` holds the Yucatán: the pyramids, the ball court, the observatory, the skull rack, the village huts and the town square.

Holding the beam still over corn or wheat presses a crop circle into it (`stepCrops`; the designs are in `DESIGNS`). `sow()` registers every field, so a new one works without extra code.

Sheep, goats, dogs, horses, donkeys and camels are at the end of `folk.py`. They stand where the cow stands so they can share her skeleton; `BEAST` in `index.html` says how each one behaves and `beast` in `TOWNS` says which town it lives in.

`hold.py` holds everything behind the seats: lockers, drawers, jars, the crate of stolen things, the plant, the dancer (`hula_*`, three pieces so she can sway) and one souvenir per town (`keep_*`), which appears once that town is finished. The lava lamp's foot and cap are modelled; its glass and wax are drawn in `index.html`.

Past the edge of every town `outskirts()` in `index.html` raises hills and fills them with trees and far-off houses. `TOWN_HILL` says how high they are and where a river or runway leaves through a gap.

The cabin faces the camera so the crew stay readable. Flying up the screen it turns to face the way it is going, then spins back (`turnShip`).

The pilots' mouths open and close: `export.py` stores a `shut` and a `jaw` pose with the open grin, and `jaws()` in `index.html` blends them.

In the page, `TOWNS` lists each town and `WHATS_ON` says which town and events each night uses. To add a town, write a `build` function like `buildDC`, add it to `TOWNS`, and give it nights. Towns are built the first time they are needed.

The old castles (`castle`, `ruin`, `stronghold` in `england.py`) are laid stone by stone with `masonry` and `turret`. Corn, wheat and bales are built in `index.html` (`sow`, `soil`, `bales`), and so is the weather: `banks` in `TOWNS` sets how many clouds drift through a town, `wet` turns on the rain.
