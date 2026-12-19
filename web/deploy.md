# Deploying the ancestor site

Order, always: build, `gate.py`, eye check by a fresh run ([quality-gate.md](quality-gate.md)), then deploy. Nothing that has not passed the gate goes live. In this public version the agent never deploys on its own: it prepares the deploy folder and gives the user the command, unless the user's own configuration explicitly allows `rod-web` to deploy.

## Surgical deploy

When several sessions work on the site at the same time, the working folder is never a safe source for a deploy: it holds other sessions' half-built pages, previews and stale files. A full rebuild from it can publish an unfinished page or roll back someone else's fix.

So every deploy is surgical:

1. Start from a **copy of the live state**: the folder of the last deploy, or a download of what the host serves now. Keep it as `genealogy/web/_live-<deploy-id>/` and never edit it.
2. Add **only your changed files** (the pages you changed and passed through the gate, the new images they use) on top of a copy of it.
3. Deploy that folder. It becomes the new live state; tell the other sessions its id.

`builder/deploy_surgical.py` does steps 1 and 2 and refuses when something is off:

```
python web/builder/deploy_surgical.py --live genealogy/web/_live-0007 --built genealogy/web/out \
    --to genealogy/web/_deploy-0008 --changed anna-novakova-1871.html index.html img/school-1910-v2.jpg --dry-run
```

It refuses when a changed path is absolute or leaves the built folder; when a changed page (`.html`, `.htm`, `.xhtml`, any case) is a `_preview-` page, did not pass `gate.py`, or changed after the gate ran (the gate report holds a sha256 of every page and of every file it uses, so resetting a file's time does not help); when an asset is not used by a page that passed the gate, or changed after it; when a file type is not a known web asset; when a changed image would overwrite a live file of the same name with other content (a changed image needs a new name, caches keep the old one; the builder names the stylesheet by its content hash for the same reason); when a changed page refers to a file that is neither live nor in the change list; when a changed page is not linked from the index the deploy folder will have; and when a new `index.html` would drop links to pages the live index has (another session's pages), unless you pass `--allow-unlink` on purpose. It copies the live state without `_gate/`, `_preview-` pages and manifests (host files such as `_headers` and `_redirects` stay, with a warning that the gate does not check them), assembles everything in a new temporary folder next to the target and renames it only at the end; on failure it removes only that temporary folder. It never touches the live copy or the built folder, never overwrites a manifest, and prints the deploy command for the user instead of calling a hosting tool.

**The very first deploy** has no live state yet: use an empty folder as `--live` and list every file of the gated build except the gate's own files:

```
mkdir -p genealogy/web/_live-0000
cd genealogy/web/out && FILES=$(find . -type f ! -path './_gate/*' ! -name '_preview-*' ! -name '*.manifest.json' | sed 's#^\./##') && cd -
python web/builder/deploy_surgical.py --live genealogy/web/_live-0000 --built genealogy/web/out --to genealogy/web/_deploy-0001 --changed $FILES
```

**Did someone deploy while you worked?** At the start of your session take a snapshot of the live copy, and pass it when you deploy: the script refuses to replace a live file that changed since then.

```
python web/builder/deploy_surgical.py --snapshot genealogy/web/_live-0007 genealogy/web/_snapshot-mine.json
python web/builder/deploy_surgical.py ... --base genealogy/web/_snapshot-mine.json
```

Before a deploy, agree "clear" with the other sessions; after it, announce the new live id.

## Build lock

Two builds at once overwrite each other's pages. Builds of shared files (the index, the menu, the CSS) run under a lock: a folder that is created atomically.

```
if mkdir genealogy/web/_build.lock; then
  echo "my-session pid $$ started $(date +%s)" > genealogy/web/_build.lock/who.txt
  python web/builder/build.py genealogy/web genealogy/web/out
  rm -f genealogy/web/_build.lock/who.txt
  rmdir genealogy/web/_build.lock
else
  echo "LOCK HELD"; cat genealogy/web/_build.lock/who.txt
fi
```

There is **one** lock for the site: `genealogy/web/_build.lock`. `sh web/builder/locked-build.sh genealogy/web genealogy/web/out` uses it by default and releases its own lock on an error, Ctrl+C or a normal kill. `python web/builder/build.py genealogy/web genealogy/web/out --lock genealogy/web/_build.lock` does the same in Python: it exits 3 when the lock is held and refuses a lock folder inside the out folder. Neither can release a lock when the process is killed hard (kill -9, a crash of the machine): see Stale lock below.

**Never** write it as `mkdir lock && build; rm lock/who.txt; rmdir lock`. When `mkdir` fails because another session holds the lock, `&&` skips the build but `;` still runs `rmdir`, so you delete the other session's lock and the next build runs over theirs. Remove the lock only in the branch where your own `mkdir` succeeded. When the lock is held: wait (for example 30 seconds) and try again; never delete a lock you did not create. Always write `who.txt`, so an orphaned lock can be traced to its owner and released by them or by the user.

## Stale lock

The lock folder holds `who.txt` with the process id and the start time. A lock whose process is gone stays until someone removes it. Do not remove it by hand while anyone may be building. `build.py --break-stale-lock MINUTES` removes it only when it is older than MINUTES **and** its process no longer runs (checked without touching any process), then takes the lock itself. If `who.txt` is missing, only the age counts; ask the user when in doubt.

## After every deploy

1. If the site is behind a password, check it **without** the password:

   ```
   curl -s -o /dev/null -w "%{http_code}" https://YOUR-SITE/
   ```

   It must print `401`. Anything else means the site is open to everyone or down. Say so as the first line of your report and **stop all further deploys** until the user has fixed it.
2. Open each changed page and check it by its new file names (not only the 401): the new images are there, the page is linked from the index and the tree.
3. The deploy folder is the new live copy for the next surgical deploy.

## Password on Netlify

The whole site sits behind HTTP Basic Auth done by a Netlify Edge Function: [hosting/netlify/edge-functions/site-auth.ts](hosting/netlify/edge-functions/site-auth.ts). The browser asks for a name and a password once; every path is guarded, including images.

1. Put [hosting/netlify.toml](hosting/netlify.toml) and the `netlify/` folder next to your deploy folder `_deploy/`.
2. In Netlify, site settings, environment variables: `SITE_USER` and `SITE_PASSWORD` (scope at least Functions). They are never in a file or the repo. Without them the site answers 503 to everyone (fail closed).
3. Copy `hosting/static/_headers` and `robots.txt` into `_deploy/` with every deploy: no indexing, security headers, scripts and styles only from the site itself (that is why fonts and any map library are hosted with the site, not from a CDN).
4. Deploy (the Netlify CLI or the web interface), then check without the password that it prints `401` (above, "After every deploy").

Every production deploy uses Netlify build credits; a site deployed many times a day needs a paid plan, a family site deployed a few times a week usually does not. Check the current plans on netlify.com.
