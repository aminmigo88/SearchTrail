# SearchTrail 0.3.5 — Safari browsing trails

Tap the floating arrow to return directly to the page that led here. Tap the separate ☰ button for a branching trail, saved history, bookmarks and settings. Holding the arrow is still an optional shortcut. Sources can be any permitted HTTP/HTTPS website.

## Firefox for Android

SearchTrail uses the floating return arrow and trail menu on permitted webpages. The Firefox build runs on Android Firefox 142 or newer, keeps browsing data on the device, and disables the extension in private browsing. It tracks links it opens itself, including Google results. Firefox for Android doesn't expose the opener tab for all new tabs. A link opened through Firefox's own long-press menu may therefore start a new trail.

Build the XPI with `python3 scripts/build_webextension.py firefox`. The output is `dist/SearchTrail-0.3.5-firefox-android-unsigned.xpi` for this version. Run `npx --yes web-ext@10.9.0 lint -s dist/firefox --warnings-as-errors` to validate it.

- **Regular Firefox, permanent install.** Submit the XPI to [Mozilla Add-on Developer Hub](https://addons.mozilla.org/developers/addon/submit/distribution), choosing **On your own** for private distribution. Download the signed XPI. On the phone, open **Settings → About Firefox**, tap the Firefox logo five times, then go back to **Settings → Install Extension from File** and select the signed XPI. Open a fresh website to see the controls.
- **Temporary development install on regular Firefox.** Use `web-ext run --source-dir dist/firefox --target firefox-android --firefox-apk org.mozilla.firefox` from an ADB-connected computer. [Mozilla's Android development guide](https://extensionworkshop.com/documentation/develop/developing-extensions-for-firefox-for-android/).
- **Video Assistant** is a separate, optional [Firefox Android add-on by SURTUR](https://addons.mozilla.org/firefox/addon/video-assistant-gestures/). Install it from Mozilla to get floating playback controls alongside SearchTrail.

The Firefox Android workflow validates the XPI and exercises navigation, local bookmarks and Video Assistant in the release Firefox app on an Android emulator.

## Samsung Internet for Android

The Android port starts with the same SearchTrail code as Safari. A Chromium Manifest V3 build is available for compatibility testing. Samsung's Android extension program supplies its own onboarding documentation and packaging tools. Samsung Internet installation, Secret Mode isolation, and phone behavior still need verification. The Chromium ZIP is a development build for desktop testing.

[Samsung Internet Extensions program](https://developer.samsung.com/browser/android/extension-guide.html) · [Partner application](https://developer.samsung.com/partner/SamsungInternet/form?formName=Samsung%20Internet%20Extension%20For%20Partners)

Build the unpacked extension and ZIP with Python 3. The browser test uses the project’s Playwright dependency and a disposable Chromium profile.

```sh
python3 scripts/build-chromium.py
npm ci
npx playwright install chromium
node tests/chromium-smoke.cjs
```

To try it on desktop Chromium, enable Developer mode on the Extensions page, choose **Load unpacked**, and select `dist/chromium`. The zip is under `dist/`. The test exercises real tab activation, same-tab returns, bookmarks and the pop-up guard. Samsung's program will need to confirm its support for content scripts, tab events and identity, extension messaging, background lifetime and session storage before phone packaging.

## New in 0.3.5

- **Zoom:** the buttons step aside while you pinch-zoom into a page and come back when you zoom back out. An open menu closes when you zoom in. (Safari zooms the whole page, including anything an extension adds, so the buttons cannot simply keep their size.)
- Builds now run only when started by hand, and each IPA is kept for 30 days.

## New in 0.3.4

- **No repeated pages in a trail:** going to a page that is already in the same trail (for example switching between a site's Home and Series links) returns to that entry instead of adding it again further down. "You are here" moves between the entries.
- Repeats saved by earlier versions are shown once in the Trail, at their first occurrence; pages opened from a repeat appear under it. History still lists every visit.
- Safari Back between repeated pages returns to the right entry instead of starting a new trail.
- After you return to a page by a link, the arrow on that page leads to the page that first led to it (or opens the menu); Safari's Back still goes to the page you just left.

## New in 0.3.3

- **Pop-up blocker:** stops websites from opening another website in a new tab when you tap (pop-under ads). It is on for all websites. Links you tap still open, including links to other websites such as downloads and documents, and a website may still open its own pages in a new tab.
- How it works: script pop-ups (`window.open`), link clicks made by scripts, and invisible layers covering the page that open another website are stopped inside the page. If a pop-up tab still gets through, SearchTrail closes it at once, switches back to the tab you were on, and does not save its pages. A tab counts as a pop-up only when it opens right after a tap on the page, goes to another website, and is not the link you tapped; long-press "Open in New Tab" is left alone.
- A small pop-up symbol with a red cross appears above the two buttons for a moment when something was blocked.
- **Settings:** "Block pop-ups" switches the blocker on or off. "Allow pop-ups on this site" makes an exception for the current website (some sign-in windows open this way).
- Limits: a website can still send the current tab itself to an ad page; the arrow brings you back. Safari must report which tab opened a new tab for the backup closing; otherwise the most recently tapped tab is used.

## New in 0.3.2

- **Same address = same page:** an address that only changes after `#` (a jump to a section, a Google video preview) stays the same entry. A different path or a different `?…` part is a new page, saved as a child of the page you came from.
- **Google search:** Google changes its own address while you stay on the results. The same search (same words, tab such as All or Images, and results page) now stays one entry instead of appearing again under itself.
- A page is never saved as a child of the same page. Copies saved by earlier versions are shown merged into the original page in the Trail, and the arrow skips them. History still lists them as separate visits.

## New in 0.3.1

- **Glass buttons:** the arrow and menu buttons are clear, blurred glass with a coloured symbol, so the page stays visible behind them. The arrow turns red when SearchTrail reports an error.
- **Stacked menu button:** ☰ sits directly above the arrow. Swipe it toward the screen edge to tuck it into a thin tab; drag the tab back out, or tap it, to show it again. The choice is saved across websites. Holding the arrow still opens the menu while ☰ is tucked away. Safari's own edge swipe (Back from the left edge, Forward from the right) can take a drag that starts at the very edge; tapping the tab always works.
- **One-handed menu:** the menu opens up from the bottom edge with the buttons floating over its corner. Section tabs form one row along the bottom, and the History and Bookmarks search boxes sit just above them. Only what the buttons actually cover is moved aside; list rows can scroll underneath the see-through buttons, with extra room so every row can be moved clear. Short pages sit at the bottom of the menu, and the Trail opens with "You are here" in its lower part. Close with × on the menu button or by tapping the page outside the menu; there is no Close button at the top. Placing the buttons bottom-left mirrors the layout.
- The version number is no longer shown in the menu.
- **Speed:** menu data starts loading when ☰ is touched, or 0.25 s into holding the arrow. History pages and searches read stored days in growing batches (a search with few matches over 100,000 visits takes about 16 storage reads instead of 200). The interrupted delete/clear journal is checked once per background start instead of on every action.

## New in 0.3

- Separate source and menu buttons, layered over the panel. The sheet extends down behind them; section navigation uses the remaining footer space. Placement moves both buttons together.
- SearchTrail bookmarks: save the current page or ☆ a history row, search, open and remove. Bookmarks survive clearing history. Safari’s native bookmarks and native bookmark panel are not accessible through this feature.
- JSON export includes bookmarks; Restore backup merges SearchTrail backups without deleting existing visits. Repeated imports do not duplicate visits. Conflicting IDs are rejected. Import limit: 50 MB in the interface and 100,000 visits.
- Recovery journal for interrupted deletion/clear; Repair history index rebuilds derived data while retaining visits.
- Bounded 250-row history chunks and trail segments, including migration of existing data. Truncated tab memory no longer guesses the identity of repeated URLs.
- Large trees clearly label partial views. Earlier path walks farther back; All trail pages opens paged history filtered to that trail. Branches can collapse. Deep paths stop adding horizontal indentation.
- iOS marketing version derives from the manifest version. Build number uses the Actions run number.

## Navigation

- **Tap:** return to the immediate source without opening the panel. An existing source tab is activated directly. If that page is no longer open, its saved URL loads in the current tab. Result tabs are not closed automatically.
- **Hold for half a second:** open the trail tree. The current path is highlighted; sibling branches remain visible. Tap any saved node to revisit it. To jump farther back than the immediate source, select an ancestor in the tree.
- **Any website:** ordinary same-tab links retain normal website behavior. SearchTrail observes their source. Normal `_blank` links are opened with explicit source tracking. Google result links still open in a new tab by default; this is optional in Settings.
- **Bottom sheet:** the menu opens from the bottom edge; its Trail / History / Bookmarks / Settings tabs and search boxes sit at the bottom, beside the buttons. Default button location is bottom-right, with 16 px clearance inside the webpage viewport.
- **Saved placement:** hold the button → Settings → choose one of four corners and an edge distance. Dragging the button also saves the nearest corner and distance. Settings apply across websites. These settings are in the Safari extension panel/popup, not the native container app.
- **Arabic and other RTL pages:** the controls keep their own layout direction; page titles can display in their own writing direction. URLs are displayed readably without exposing a long encoded query in each row.
- Existing 0.1 visit records remain available in History. Their missing navigation relationships are not reconstructed.

## Install or update

1. Download the unsigned IPA from a successful [GitHub Actions build](https://github.com/aminmigo88/SearchTrail/actions). Extract the artifact ZIP if downloading from GitHub.
2. Import the IPA into Feather. Sign with your working certificate/profile and **retain embedded app extensions**. Both the host and `.appex` need suitable signing/provisioning.
3. To preserve data, install over the old version using the same signing identity and bundle identifiers; do not uninstall first. Signer behavior can affect data retention. Export valuable history before upgrading. Version 0.3 can restore SearchTrail JSON backups.
4. Open SearchTrail once; enable it and website access in **Settings → Apps → Safari → Extensions**. Keep Private Browsing access off.
5. Reload existing Safari webpages so they use the new content script. Test with fresh links; older pages cannot supply missing parent relationships retroactively.

No certificate, provisioning profile or private key belongs in this repository. Builds are unsigned.

## Device acceptance checks

- Open ☰ directly and confirm the arrow still returns to the source while the panel is open. Check that both buttons remain touchable above the sheet at all four placements.
- Save a bookmark, clear history, reopen the bookmark. Export and restore a backup. Confirm Safari bookmarks are unchanged.
- Check portrait/landscape and keyboard appearance at narrow widths; the bottom navigation and floating buttons must not overlap.
- Swipe ☰ toward the edge, reload and visit another website: it should stay tucked. Bring it back by dragging and by tapping the tab, at both right and left placements (watch for Safari's edge swipe at the left edge).
- Open History, tap the bottom search box and type: the box and tabs must stay visible above the keyboard. Tap the page outside the menu: it should close.

- From any ordinary website, open a link in the same tab. Tap the arrow: it should load the source in this tab. If the source still exists in another tracked tab, that tab should activate instead.
- On Google, open several results. A tap on each should return directly to its search. Open a second search and verify each result returns to the correct source.
- Navigate A → B → C, return to A, then open D. Hold the arrow: the tree should contain A → B → C and A → D, with your current branch highlighted. Native Back/Forward should restore known nodes where identifiable.
- Open a new-tab link from a non-Google page and follow another link within the result. The immediate source should now be that result page; the original source should remain an ancestor in the tree.
- Close a source tab, or navigate it to an unrelated page. Returning should load the saved source in the current result tab and leave the unrelated tab untouched.
- Hold → Settings → Bottom left. Reload and visit another website: placement should remain. Check all corners, dragging, screen rotation and keyboard visibility.
- On a site with pop-under ads, tap links: no ad tab should stay open, the red-cross symbol should flash above the buttons, and ad pages should not appear in History. Tap a download or document link to another website: it should open. Long-press a link → Open in New Tab: it should stay open. Turn Settings → Block pop-ups off and on, and try "Allow pop-ups on this site".
- Verify private pages are absent; pause and exclude a site, then verify new pages there are not recorded. Test history search, deletion and JSON export.

## What is recorded

Page nodes contain a title, full URL, timestamp and (when established) a parent node ID. The graph and history are stored locally in extension storage. Tab identities and document mappings are temporary session data. No backend, analytics or remote scripts.

Relationships come from observed link taps, validated same-tab referrers, known document restoration and Safari's opener metadata. A navigation with no reliable parent starts a new tree. Reloads/restores reuse a known node instead of adding a loop. Addresses that differ only after `#`, and Google searches with the same search, count as the same page; a page is never a child of the same page. Going to a page that is already in the same trail, by a link or Back, returns to that entry instead of adding it again. Sites that use `#` addresses for different screens are recorded as one page. SearchTrail is a graph of observed pages, not a timestamped log of every back-button action.

Private tabs cannot record, read normal history or change settings. Pausing/excluding prevents recording and clears the current source relationship for that page. Deleting history affects SearchTrail only, not Safari History.

## Limits

- SearchTrail cannot alter Safari's native Back button, swipe gesture, toolbar or tab-switch animation. It uses its own floating button.
- Returning to a source that is no longer open loads its saved address; this may reload the page and does not restore form state or scroll position. It does not replay POST requests.
- Sources are supported on any **permitted** HTTP/HTTPS site, but perfect capture is not guaranteed. Browser-internal pages, Private Browsing, in-app browsers, restricted documents and pages without permission are outside its view.
- Native context-menu/modifier new tabs depend on Safari supplying opener information. Site-script popups, rapidly followed redirects, canceled link clicks, and rapid SPA changes may produce incomplete paths. Ambiguous back/forward restorations are left unlinked rather than guessed.
- Website same-tab behavior is preserved; links explicitly requesting a new tab are managed to retain their source. Site-specific handlers on such links may behave differently. Google interception can be disabled in Settings.
- Visible-page route changes are checked every 750 ms. Same-URL history-state changes are not distinguished. The extension does not modify website `history.state` or intercept POST form submissions.
- Old visit records lack parent IDs. Updating cannot reconstruct their trees. Session source matching resets after a browser restart; persisted graphs remain and their saved URLs can be reopened.
- Tree view loads at most about 1,000 nearby pages of a trail and displays at most 300, with up to 150 ancestors; older pages of a very long trail are noted as not shown. History loads 100 pages at a time. Saved history is indexed by day and by trail segment, with bounded data chunks. Index metadata and rare-match searches still grow with stored history; performance is not constant for every operation. A search with few matches still checks older days until it fills a page. The first launch after updating indexes existing history once. No automatic deletion; export backups. Removing extension data/uninstalling can remove it.
- UI checks use desktop WebKit with a mobile viewport and simulated extension APIs. Safari/iPhone signing, real touch behavior, viewport/keyboard handling and extension transport require device testing.

## Build and verify

```sh
npm run check
npm test
# Optional WebKit interface checks (requires dependencies/browser binaries):
npm ci
npx playwright install webkit
npm run test:ui
# macOS with Xcode:
bash scripts/build-ios.sh
```

The workflow runs logic and WebKit interface checks on Linux, then compiles on macOS for real iPhones and validates the embedded Safari extension before publishing an unsigned IPA. It runs only when started by hand: Actions → Build SearchTrail for iPhone → Run workflow. The IPA is kept for 30 days, interface screenshots for 7.

The stable bundle IDs are `app.searchtrail.SearchTrail` and `app.searchtrail.SearchTrail.Extension` before re-signing.

## References

- [Apple: Safari extension compatibility](https://developer.apple.com/documentation/safariservices/assessing-your-safari-web-extension-s-browser-compatibility)
- [Apple: Packaging a web extension](https://developer.apple.com/documentation/safariservices/packaging-a-web-extension-for-safari)
- [Apple: Running a Safari web extension](https://developer.apple.com/documentation/safariservices/running-your-safari-web-extension)

Prepared 19 November 2026.
