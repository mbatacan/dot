# Feature

1. `/how` on the area to find where the change belongs and what already does something similar. A design with open decisions: `/lock-in` first.
2. State the success criterion as something checkable (a test, a metric, an output).
3. If the user will see the change on screen, show a mock outside the app first, drawn with the app's real art, fonts and colours (not a rough sketch), with anything new made to the same standard (a 3D model in a 3D scene, not a flat drawing), and wait for their pick. When it is built, run it locally, open the page for them, and say where it is. Say which data the page shows (demo or real). When the user must look at several images to decide (sort, pick, label), put them on one numbered page in the browser pane instead of describing them in chat. To review an app's screens, give a page the user can click through, not a sheet of screenshots, and say which parts are only pictures. Keep a preview page inside the project folder, ignored by git: the app's built-in browser does not run scripts on a page outside it. Do this before asking to commit or ship.
4. Write the test first when the behaviour is testable.
5. Implement the minimum that passes. No options nobody asked for.
6. Run the suite, lint, and type check. `/blast-radius` before shipping shared code. For anything that moves, screenshots and passing tests say nothing: record at least 30 seconds with input, log positions on every frame to find jumps and flips, check poses in frames up close, and give the user the video to judge how it feels.

Check: the success criterion is shown to hold, with the command that showed it.

After: suggest `/learn <area>` for a short lesson on what changed (the user runs it).
