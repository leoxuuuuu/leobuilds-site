# leobuilds.ca

This is the source for my portfolio site, [leobuilds.ca](https://leobuilds.ca). The site is a workshop I built in Blender, and each project sits at its own station. You can click an object to open that project, or use the Projects menu to see a plain list.

## What's in the repo

| Path | Contents |
| --- | --- |
| `workbench/src/main.js` | Page UI, project panels and links |
| `workbench/src/local-scene.js` | The WebGL renderer the live site uses (no dependencies) |
| `workbench/src/lakeshore.js` | Rain, snow, seasonal foliage and the water |
| `workbench/public/projects.json` | All project text, captions and links |
| `workbench/public/assets/` | Photos, videos, CAD files and the web model (`workshop.glb`) |
| `workbench/scene/` | Python scripts that build the scene in Blender |
| `work/package-public.mjs` | Assembles the files deployed to Cloudflare Pages |

## Running it locally

```
node workbench/serve.mjs
```

Then open http://127.0.0.1:4173/. You don't need to install anything.

## Not included

I left out the editable Blender file (`Workshop.blend`), the STEM Racing team's v16 car body STL and the 65 MB offline HTML. Without the STL, `scene/build.py` can't rebuild the whole scene, but the site still runs from the web model in this repo.

## Credits

The plants, ferns and mossy rocks come from [Poly Haven](https://polyhaven.com) under CC0.
