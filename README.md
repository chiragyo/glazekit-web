# glazekit-web

Website for **GlazeKit**, the glass home-screen widget studio for Android.

Static site served by GitHub Pages (no build step, no trackers, no external requests).

| Page | Path | Use |
|---|---|---|
| Home | `/` | Landing page |
| Privacy Policy | `/privacy/` | Play Console → App content → Privacy policy URL |
| Terms & Conditions | `/terms/` | Store listing / in-app link |

## Publish
1. Push this folder's contents to the root of the `glazekit-web` repository (`main` branch).
2. GitHub → Settings → Pages → Source: *Deploy from a branch* → `main` / `/ (root)`.
3. Pages URLs: `https://<github-user>.github.io/glazekit-web/privacy/` and `.../terms/`.

`.nojekyll` makes GitHub Pages serve the files as they are.

When the app changes what it collects or which permissions it asks for, update `privacy/index.html` and its "Last updated" date.
