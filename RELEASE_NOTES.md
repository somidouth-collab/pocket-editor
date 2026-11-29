# Pocket Editor — 2026.11.29

Created by **Somi Douth** · somidouth@gmail.com

- Added background checks for new stable PyPI releases, a nonmodal update notice, manual Check for Updates, release links and a copyable upgrade command. Notifications support Later, Skip version and saved preferences; updates remain user-controlled.
- Expanded Git Project with a searchable changes list, staged/unstaged status, scope filters, totals, selection-preserving automatic refresh and file opening.
- Added read-only staged and working-tree diff previews, including untracked text, rename handling and bounded binary/large-file notices. Reviewing changes never stages or commits them.
- Updated Help, packaging checks and regression coverage for notifications and Git review.

Upgrade with `pipx upgrade pocket-editor`, then restart. Runtime directories are version-specific; earlier drafts and preferences remain in the earlier runtime folder. Update checks contact public PyPI without sending project content. Windows 10 manual verification remains outstanding. License remains undecided.

---

# Pocket Editor — 2026.11.27

Created by **Somi Douth** · somidouth@gmail.com

- Added Web Tools for local HTML/CSS/JavaScript formatting and context-aware autocomplete, plus JSX/TypeScript, SCSS/LESS, syntax checks, snippets and HTML script/style completion. Includes tool setup, saved preferences, Help and a web demo.
- Fixed HTML formatting so closing tag brackets stay attached, preserving inline whitespace; verified repeat formatting and tag structure across all 18 HTML Help pages.
- Matched HTML opening/closing tag delimiter colors while preserving literal brackets in text and attribute values.
- Upgraded Project Terminal with a persistent interactive PTY shell, input, resize, history, Tab completion, Ctrl+C, ANSI rendering, scrollback and alternate-screen support. One menu bar groups terminal actions, project commands, view options and existing settings; the batch command runner remains available.
- Fixed terminal selection visibility above ANSI colors and stable selection/menu behavior during live output. Right-click menus open on release and preserve selection.
- Added background external-file monitoring: clean UTF-8 files refresh automatically, unsaved edits receive Reload/Keep Mine notices, changed tabs show an indicator, and Save checks disk content before overwriting. Includes atomic-replacement detection, deleted-file protection, draft baselines and cancellable check processes.
- Updated setup instructions, local Help, examples, packaging and regression coverage.

The core editor still needs only Python and Tk. Web Tools additionally needs Node.js LTS and its Install / Repair Tools action. Interactive Terminal uses its optional Install / Repair Engine action; the existing command runner works without that engine. Downloaded dependencies and local runtime environments are not bundled in source/PyPI packages.

Upgrade with `pipx upgrade pocket-editor`, then restart. Runtime directories are version-specific; previous drafts and preferences remain in the earlier runtime folder. Full Windows 10 manual validation remains outstanding. This terminal is a lightweight VT-style emulator, not a complete xterm replacement. License remains undecided.

---

# Pocket Editor — 2026.11.26

Created by **Somi Douth** · somidouth@gmail.com

- Added explicit document shortcuts and Edit-menu hints for Copy, Cut, Paste, Select All, Undo and Redo; both Ctrl+Y and Ctrl+Shift+Z redo. Select All excludes Tk’s internal trailing newline, and Paste replaces selected document text consistently.
- Added shortcuts for line editing, Go to Line, tab switching, zoom and plugin Search & Replace.
- Routed Find/Replace and next/previous search shortcuts through the Search & Replace plugin.
- Added the complete Search & Replace interface to a scrollable vertical tab, plus an optional separate window sharing its inputs and options.
- Added persistent 40–100% opacity for the separate search window; editor and dock opacity remain unchanged.
- Added a themed document right-click menu with clipboard actions, history, search, line operations, Save, Copy File Path and Close File. Menus preserve selected text, target the clicked split pane, disable unavailable actions and support Shift+F10.
- Expanded GUI regression coverage and Windows CI checks; updated local Help.

Upgrade with `pipx upgrade pocket-editor`, then restart. Runtime folders are version-specific; previous drafts and settings remain in the previous version folder. Windows CI uses a hosted Windows runner; Windows 10 manual verification remains outstanding. License remains undecided.

---

# Pocket Editor — 2026.11.22

Created by **Somi Douth** · somidouth@gmail.com

- Fixed Windows clipboard Paste with and without a selection, and empty Undo/Redo. Native Tk errors stay within Tcl event handling.
- Fixed Copy, Cut, and Clear with no selection and Edit-menu actions targeting the wrong focused text field.
- Suppressed Windows console flashes during Python formatting.
- Added FusionPHP Tools for .fpf templates: theme-aware syntax colors, formatting, autocomplete, syntax checking, and red zigzag error marks. Includes offline examples and Help.
- Added Linux Tk input-method compatibility settings to avoid XIM fabricated-key warnings while preserving a system input-method option.
- Expanded clipboard, undo, focus, and keyboard regression coverage and Windows CI checks.

Validation: 73 local tests passed. Native Windows desktop CI is required before PyPI publication; Windows 10 manual verification remains outstanding. FusionPHP checks use the local framework grammar. No external AI generation requests were made.

Upgrade with `pipx upgrade pocket-editor`, then restart. Runtime folders are version-specific; existing drafts and settings remain in the previous version folder. License remains undecided.

---

# Pocket Editor — 2026.11.20

Created by **Somi Douth** · somidouth@gmail.com

- Added **C/C++ Tools**: clang-format formatting, clangd autocomplete, compiler syntax checks with red zigzag errors and amber warnings, and GDB debugging with breakpoints, stepping, variables, and call stacks.
- Fixed C/C++ Tools so menu commands and vertical tabs reuse the same embedded panel. Reopening and switching tabs preserve its inputs and debugger data.
- Kept loading animations active through result rendering and display readiness. Concurrent operations have independent indicators, and pending panels can report asynchronous readiness.
- Removed the horizontal plugin toolbar. Plugins remain accessible through the menu bar, command palette, and chosen vertical tabs. The Plugins window has a fixed size and vertical scrolling.
- Fixed Project Explorer item context menus, compacted its actions into one icon row, and restored the last project, expanded folders, and selection.
- Preserved unsaved drafts, document state, and split views across normal editor restarts. Explicit Save still controls writes to project files. The editor paints before incremental plugin registration.
- Improved AI Assistant connection repair and Gemini model discovery. Repair refreshes available models without automatically retrying generation or choosing a replacement model.
- Added a persistent SQLite index and SHA-256 content store for Team Project, changed-entry manifest sync, version-based conflict checks, and local conflict recovery copies.
- Added invitation roles (read-only, member, admin), project-folder restrictions, and **Remove Client** to invalidate unwanted client keys across host restarts.
- Updated local Help, installation instructions, examples, and plugin development documentation.

## Requirements and scope

C/C++ features require external tools. On Debian: `sudo apt install clang-format clangd gdb build-essential`. Single-file debug builds are supported; build multi-file projects with their existing build system and select the resulting executable. LLDB, remote debugging, and interactive debug-program input are not implemented.

Team sync remains explicit and host-authoritative. Resumable transfers, push notifications, per-client quotas, automatic backups, and a history-restore GUI are not included in this release. Legacy clients retain hash-based checks; update both ends for version-based checks.

Linux GUI checks and real clang-format, clangd, compiler, and GDB tests passed. Windows compatibility checks cover selected protocol and executable-discovery code; Windows/macOS desktop behavior remains unverified. AI tests use offline transports and do not guarantee provider/account availability.

The source archive and PyPI package exclude private settings, session drafts, invitation files, credentials, caches, and local tool downloads. Versioned PyPI runtime folders remain separate; restart after upgrading. License remains undecided.
