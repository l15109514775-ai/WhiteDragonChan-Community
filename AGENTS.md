# WhiteDragonChan

Start with AI_INDEX.json. Read ai/package.json for the B72 Blender archive and ai/showcase.json for the separate V73 video. The asset and tool licenses have different scopes.

- Verify the downloaded archive against the trusted release digest with tools/check_package.py before opening it. The checker runs offline and does not execute Blender files.
- In the extracted archive read NOTICE.txt and AI_INDEX.json. Work on a copy. Keep both cache directories in their original positions relative to the scenes.
- The selfie animation uses frames 1–108 at 24 fps. Use integer frames with motion blur disabled. Changes to topology, vertex order or motion can invalidate caches.
- tools/render_part.py reports a range by default. Start with a preview frame and use a fresh absolute output directory. See USAGE.md for commands and lib/README.md for PC2 utilities.
- Run python -B lib/test_motion.py -v after changing the utilities. Preserve attribution. Keep local project paths, private correspondence and account data out of shared files.
