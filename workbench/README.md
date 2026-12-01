# Leo Xu’s engineering workbench

Double-click **Open-Workbench.html**. The page includes the 3D model, project photos, videos, CAD files and résumé. The GitHub, LinkedIn and YouTube links need an internet connection. Contact me opens an email draft addressed to Leo.

On a desktop, drag the scene to look along the bench. On a phone, swipe across the room or open **Projects** in the upper right. Select a build to see Leo’s role and the team’s work. **Back to workbench** or Escape returns to the room. Open the laptop for the résumé and profile links. Click a wiring diagram or concept sheet, then choose **Actual size** to read the fine print.

The router and printer run short demonstration paths. A cyclist passes the windows on the gravel path. Open the e-bike project and select **Watch the cyclist outside** for a closer view. The 737 project has a separate **Watch the window flyby** button. Rain starts around 15 seconds into a visit and returns between clear spells. The trees change colour in autumn and take on snow in winter. **Pause motion** holds the scene still. Reduced-motion preferences skip camera flights.

## Editable files

| File | Contents |
| --- | --- |
| `public/projects.json` | Project text, roles, media captions and links |
| `scene/Workshop.blend` | Editable room, tools, parts, materials and animation tracks |
| `public/assets/workshop.glb` | Web model, eleven station anchors and animations for the machinery, aircraft and cyclist |
| `public/assets/737-Livery.jpg` | Full-resolution photograph of the Blender miniature |
| `scene/aircraft.py` and `scene/garden_path.py` | Editable 737 geometry, path and articulated cyclist |
| `public/assets/workshop.png` | Wide Blender Cycles render |
| `public/assets/MotionTrack-enclosure.f3d` | Leo’s native Fusion enclosure |
| `public/assets/STEM-Racing-body.f3d` | Team racing-car body and decal artwork |
| `scene/spartan_apex.py` | Aries reconstruction from the team’s DECODE portfolio photographs and CAD views |
| `scene/peak-v16.stl` | Original v16 machining mesh |
| `scene/motiontrack-case.json` | Sampled boundary loops from the lid and case in the native Fusion file |
| `scene/lakeside.py` | Window construction, marker station, CAD display models and flyby path |
| `src/lakeshore.js` | Seasonal colour, water movement, rain and snow |

In Blender, choose **737 product photograph** in the scene selector to edit the studio camera or lighting and render the aircraft again.

The car body uses the supplied STL. The assembled wheels and wings are reference models. The aircraft outside uses the workshop miniature and Leo’s livery colours. Leo’s simulator screenshots and finished-car render appear in their project pages. The marker is the design project. The pencil cup and lakeside setting are illustrative.

## Run and rebuild

From this directory, run `node serve.mjs` and open [127.0.0.1:4173](http://127.0.0.1:4173/). This local server and the standalone page include a dependency-free WebGL renderer. For the Vite and Three.js entry, run `npm install` followed by `npm run dev`.

The web model has fixed surface textures derived from the Cycles photographs. The build checks which surfaces each camera could see. Shadow receivers have their own baked lighting maps. During an orbit, the browser moves the camera through the textured geometry. The original stills also serve as a fallback when WebGL is unavailable.

To regenerate the editable scene, photographs and web model with Blender on Windows, run the following from the extracted folder.

```powershell
& "C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe" --background --python-exit-code 1 --python .\scene\build.py
```

Rebuilding writes new generated files. Save manual Blender edits under another name first. After updating the content or assets, run `node bundle-local.mjs` to produce a self-contained HTML file.

## Third-party assets

The potted plants, shrubs, ferns and mossy rocks come from Poly Haven (polyhaven.com) under CC0. `scene/dressing.py` downloads them into `scene/cc0` on the first build and decimates them for the web. `scene/flex_parts.py` separates the CNC hose and printer filament so the browser can bend them with their carriages, and records the light and exhaust positions for the flyby.
