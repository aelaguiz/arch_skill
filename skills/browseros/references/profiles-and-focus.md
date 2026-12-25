# Profiles and Focus in BrowserOS neo

Read before choosing a profile, creating a window, or working a page that
misbehaves in the background. `SKILL.md` owns the rules; this file has the
mechanics. The description of neo's `run` tool is the source of truth for exact
arguments.

## Contents

- Choose and verify the profile
- A profile with no window
- Background work
- Calls that take focus, and what to use instead
- Identity beyond the profile

## Choose and verify the profile

```text
neo.selectProfile({ name })   queues the profile for your NEXT run; this run stays where it was
neo.getProfile()              { bound, binding: { name, directory, browserProfileId }, status }
neo.clearProfile()            queues the return to Work (Default) for your next run
```

Never open, list or touch a page in the run that calls `selectProfile` or
`clearProfile`. That run is still in the old profile, which for a new session
is `Work`. `SKILL.md` has the three runs to copy.

`selectProfile` takes the exact, case-sensitive name or a `browserProfileId`;
an unknown name fails `profile_not_found`. It loads nothing and opens nothing.
`getProfile` reports the name and directory, and `status.error` when the
choice has gone stale. A stale choice fails until you choose again; it never
falls back to whatever window is focused. `browserProfileId` values are for
neo; the name and directory are what go in notes.

`context.pages()` and `neo.listWindows()` see only the chosen profile. That is
why `getProfile` is the proof: a session with nothing chosen that lists a
ChatGPT tab is looking at `Work`'s ChatGPT, whatever the tab title says.

`selectProfile({ name, windowId })` also picks which of the profile's windows
new pages go to, and `strict: true` pins every run to it. Use it when the
profile has several windows and the user wants your work in one of them.

## A profile with no window

Most profiles are not loaded until someone uses them. A listing in one that
isn't fails `profile_not_loaded`. Once the profile is chosen and proved, open
its window in one run and use it in the next, since a new window's tab may not
be listed until then:

```js
const got = await neo.getProfile();
if (!got.bound || got.binding.name !== '<profile>') throw new Error('wrong profile');
await neo.loadProfile(got.binding.browserProfileId);
const { windows } = await neo.listWindows();
if (windows.length) return { windows: windows.length };  // it has one: use context.newPage()
return { windowId: (await neo.openWindow()).window.windowId };
```

```js
const got = await neo.getProfile();
if (!got.bound || got.binding.name !== '<profile>') throw new Error('wrong profile');
const [page] = context.pages();                          // its only tab, the starting tab
await page.goto('https://example.com/');
return { tabId: page.tabId, title: await page.title() };
```

Put the first page in that starting tab. Opening a second tab while the window
holds only its starting tab has brought neo to the front of the user's screen;
navigating the starting tab has not. `context.newPage()` in a loaded profile
with no window makes a window by itself, with a starting tab you then can't
close as yours, so open the window yourself. Later `context.newPage()` calls
open background tabs normally.

Record the window and tab as created by this task and keep them for the rest
of it. At the end, `neo.closeWindow(windowId)` closes the window and all its
tabs, so call it only when every page in it is one you created. Closing its
last tab closes the window too.

## Background work

Playwright's `page` methods work on an unselected tab: snapshot, click, fill,
navigate, wait, screenshot, upload, download, PDF. `locator.focus()` focuses an
element inside the page, not the window. Neo's background tabs report
`document.visibilityState` as `visible` and `document.hasFocus()` as true, so
pages render and respond as if in front.

A failure is usually your own call: a stale ref, the wrong element (a hidden
fallback textarea), a menu you left half-open (a reload clears it), or an input
method the page ignores. Read the live element and fix the call.

## Calls that take focus, and what to use instead

| Never | Use instead |
| --- | --- |
| `page.bringToFront()` | Nothing; background tabs already act focused |
| `context.newPage()` into a window that holds only its starting tab | `goto` on the starting tab |
| `neo.openWindow()` when the profile already has a window | The existing window; `selectProfile` with a `windowId` to choose among several |
| `osascript`, `open -a`, or anything that activates an app | Nothing; leave the desktop alone |
| Handing a URL to the system's default browser (`open <url>`, a CLI's browser launch) | `context.newPage()` in the right profile |

A site action can still open a tab or a popup. Relist, report it, and leave
it; activating something to undo it interrupts the user twice.

When a step truly needs the user, leave the page as it is, name the profile
and tab title, and let them switch to it when they are ready. After they say
it is done, relist and reread the page and the profile before acting.

## Identity beyond the profile

The profile says which cookie jar a page uses. It does not say which account
or workspace the site is signed into, and matching titles or project names
across profiles prove nothing. Before authenticated work, read a safe
in-site marker (the workspace or project name) on the page itself, and keep
it in the notes beside the profile, page ID, and sanitized origin and path.
Leave query strings, fragments, emails, and tokens out of notes.

Page IDs, window IDs, and refs change when tabs close, the browser restarts,
or the page rerenders. They address something you verified; they are not
the verification. Never navigate a page you are preserving away just to
check where it is.
