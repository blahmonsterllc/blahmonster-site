# Nobody Saw Nothing: models

The pilot, saucer and refits are modelled by Blender scripts, from Gordon's alien cartoons.

- `alien.py`: the pilot and the saucer
- `refits.py`: the bolt-on part for each upgrade
- `cast.py`: farmer, grandma, sheriff, cow (designs, not in the game yet)
- `kit.py`: shared modelling helpers
- `export.py`: builds the models and writes them into the game page

Rebuild (needs Python 3.13 and `pip install bpy==5.3.1`):

    python export.py ../../public/nobody-saw-nothing/index.html
