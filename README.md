# SlothMUD EQ Search

A Hugo-powered static EQ search site. The data is in `static/data/` and is updated daily from [eq.slothmud.org](https://eq.slothmud.org). Hidden items are excluded by default and can be filtered with the **Hidden** Any/Yes/No control.

## Run locally

Initialize the theme submodules if needed, then install Hugo Extended 0.167.0 (the version range declared by the Blowfish submodule) and run:

```powershell
hugo server
```

Open the local URL printed by Hugo. For a production build, run `hugo --minify`; the output is written to `public/`.

## GitHub Pages

The site uses the SlothMUD and Blowfish themes declared in `.gitmodules`, with site menus and layout settings in `config/_default/`. The workflow in `.github/workflows/deploy.yml` builds the site and deploys it to GitHub Pages on pushes to `main`. It publishes the `eq.slothmud.net` custom domain; set the repository's Pages build and deployment source to **GitHub Actions** and configure that domain's DNS for GitHub Pages.

## Data updates

`.github/workflows/update-data.yml` runs daily, a few hours after the PHP site's midnight import. It runs `tools/update_data.py`, which downloads the PHP site's JSON export and updates `items.json` and `mob-locations.json`. If anything changed, it commits the new data and deploys the site.

The script stops without changing anything if the download fails or has far fewer items or mobs than the site already has. To run it by hand:

```
python3 tools/update_data.py
```

## Search coverage

The client uses the item fields available in the JSON export. Text/VNUM search, type, class-level, stat, and flag filters combine; selecting multiple types matches any selected type, while other active filters further narrow those results. `%` and `_` act as SQL-style wildcards. All matching items are shown. With no search or filters, the 100 most recently discovered items are shown. Result groups are collapsible. Type groups, class levels, 40x requirements, exported stats, and item flags are filtered in the browser.

## Shareable searches

The URL tracks the current search and filters, and **Copy link** copies it for sharing. **Download .json** downloads the complete static item dataset. Opening a shared URL restores the query, categories (`cat`), clasp and rune attach slot (`attach`), weapon subtypes (`sub`), stats (`stat`), class levels (`Wa`, `Th`, `Ma`, `Cl`, `Dr`, `Mo`, `Ba`, `Ne`, `Av`), item flags (`forge`, `personal`, `shapeshift`, `temporary`, `drachma`), hidden-item filter (`hidden=yes`, `hidden=no`, or `hidden=any`), and sort order (`sort`). By default hidden items are excluded (`hidden=no`); `hidden=1` remains supported as an alias for `hidden=any`. Default settings are omitted to keep links short.
