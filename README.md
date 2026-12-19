# Spark Skeleton Composer - Pages

Static GitHub Pages site for **Spark Skeleton Composer** (road and grading skeletons for AutoCAD and Civil 3D 2022-2027). The source code is in `braileee/Spark.SkeletonComposer`.
No build step, no external resources (no CDN fonts or scripts), works without JavaScript. The app has no update feed, so there is no `updates/` folder.

Published at <https://braileee.github.io/Spark.SkeletonComposer.Pages/>

| URL | File | Origin |
|---|---|---|
| `/` | `index.html` | hand-written product / publish page |
| `/help/` | `help/index.html` | generated: `docs/Help/index.html` of Spark.SkeletonComposer |
| `/privacy-policy.html` | `privacy-policy.html` | generated: `docs/Help/PrivacyPolicy.html` |
| `/eula.html` | `eula.html` | generated: `docs/EULA.txt` |
| `/#support` | `index.html`, section `support` | hand-written |
| `/#screenshots` | `index.html`, images in `assets/screenshots/` | hand-written; see `assets/screenshots/README.md` |

`assets/site.css` is the one stylesheet (light / dark via `prefers-color-scheme`). `404.html`, `robots.txt` and `.nojekyll` are standard Pages files.
The Autodesk App Store form and the bundle manifest (`PackageContents.xml`) use these URLs.

## Enable GitHub Pages

Settings > Pages > *Build and deployment* > Source: *Deploy from a branch* > Branch `main`, folder `/ (root)`.

## Update from Spark.SkeletonComposer

In the Spark.SkeletonComposer checkout, after changing `docs/` or `store/`:

```
python tools/sync-pages.py ../spark.skeletoncomposer.pages
python ../spark.skeletoncomposer.pages/tools/check-links.py     # links, assets, well-formed HTML
```

then commit and push this repository. `index.html`, `assets/site.css`, `404.html` and `assets/screenshots/` are maintained by hand. When the app is published, replace the
`#app-store` link in `index.html` with the listing URL. Copy the rendered screenshots from `store/screenshots/` of the app repository to `assets/screenshots/`.
