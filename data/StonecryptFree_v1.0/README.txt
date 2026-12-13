STONECRYPT FREE - Classic Dungeon Tileset (16x16 pixel art)
=============================================================

This is the free version of Stonecrypt. It includes:
- Stone theme: 47-tile autotile walls + alternate cracked wall
- 8 floor tiles (4 flagstones, cobble, cracked, drain, stairs), dark floors,
  pits and wall shadow overlays
- 6 props: crate, barrel, chest, pot, skull, red potion
- 2 animated objects: wall torch, wooden door
- Ready-to-use Godot 4 TileSet (terrains, collisions, animations) + demo scene

The FULL version adds 3 more color themes (Moss, Sand, Infernal), 8 more floor
tiles (carpet, magic rune, moss, bones, blood...), 20 more props (bookshelf,
coffin, altar, statue, banner, weapon rack...) and 6 more animated objects
(brazier, cauldron, spike trap, candles, magic circle...):
https://callmenath.itch.io/stonecrypt

FOLDERS
- PNG/     Plain PNG sheets on a 16x16 grid + tiles.json (tile positions and the
           8 neighbors each wall tile expects), for any engine.
- Godot4/  A Godot 4.3+ project. Open it to see the demo, or copy the
           "stonecrypt" folder into the ROOT of your project (res://stonecrypt/).

GODOT 4 - QUICK START
1. Copy stonecrypt/ to res://stonecrypt/
2. Project Settings > Rendering > Textures > Default Texture Filter = Nearest
3. Create TileMapLayer nodes using stonecrypt/stonecrypt.tres:
     Floor    - Terrains tab > set 1 > "Stone Floor"
     Shadows  - attach scripts/auto_shadows.gd, set "Walls Layer", tick "Rebuild Now"
     Walls    - Terrains tab > set 0 > "Stone Wall" (everything connects automatically)
     Props    - props and animated objects, placed by hand
See stonecrypt/demo/demo.tscn for an example.

LICENSE
CC0 1.0 (public domain): use, modify and redistribute for anything, commercial or not.
Credit appreciated, not required. See LICENSE.txt.

MORE FROM CALLMENATH
A new exclusive 16x16 asset pack every month for members: https://ko-fi.com/callmenath
All my packs and tools: https://callmenath.itch.io

LIKED IT?
Please leave a rating on the itch.io page and follow me (https://callmenath.itch.io).
It takes 10 seconds and helps a lot: ratings help other devs find the pack, and
followers get notified when a new pack drops. Thank you!
