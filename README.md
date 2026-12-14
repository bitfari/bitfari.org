# bitfari.org — redesigned static site

Plain HTML/CSS/JS. No build step or server code is needed to host it.

## Structure

```
index.html                 home page
<page>/index.html          every other page (pretty URLs: /whitepaper/, /press/ …)
404.html                   not-found page (point your host's 404 at this)
assets/css/style.css       all styles (dark + light themes)
assets/js/theme-init.js    opens every visit in dark mode (toggle choice lasts for the tab session)
assets/js/main.js          menus, search, theme toggle, home-page tabs
assets/js/field.js         WebGL city-grid backgrounds
assets/js/search-index.js  generated search index for the site search box
assets/img/                logo, favicon (and remote/ after localizing images)
localize_images.py         optional: copy remote images into assets/img/remote/
```

## Hosting

Upload the whole folder to any static host (Netlify, Vercel, GitHub Pages, S3, cPanel, Nginx…).
Links use relative paths, so it also works opened straight from disk.

## Images

Some pages show images that are still hosted on the current bitfari.org WordPress
server or on web.archive.org. Before retiring the old site, run:

    python3 localize_images.py

It downloads every remote image into `assets/img/remote/` and rewrites the pages to use them.

## Editing

The pages were generated from Markdown. If you want the source files and the
generator (`build.py`) for easier editing, see the `_source/` folder.
