// Usage: osascript -l JavaScript set-default-app.js <app path> <extension>...
ObjC.import("AppKit");

const STALL_TIMEOUT_SECONDS = 30;
const POLL_INTERVAL_SECONDS = 0.25;

const workspace = $.NSWorkspace.sharedWorkspace;
// osascript has no bridge for UniformTypeIdentifiers, so `$.UTType` is undefined.
const UTType = $.NSClassFromString("UTType");

const contentTypeOf = (extension) => UTType.typeWithFilenameExtension(extension);

const opensWith = (appPath) => (extension) => {
  const app = workspace.URLForApplicationToOpenContentType(contentTypeOf(extension));
  return !app.isNil() && ObjC.unwrap(app.path) === appPath;
};

const stallDeadline = () => Date.now() + STALL_TIMEOUT_SECONDS * 1000;

// macOS asks the user to confirm each change, one dialog at a time, after the
// calls return. Only the resulting default app shows whether one was accepted,
// and the deadline restarts with each answer.
const waitForPending = (extensions, isApplied) => {
  let pending = extensions;
  let deadline = stallDeadline();
  while (pending.length > 0 && Date.now() < deadline) {
    $.NSRunLoop.currentRunLoop.runUntilDate(
      $.NSDate.dateWithTimeIntervalSinceNow(POLL_INTERVAL_SECONDS),
    );
    const remaining = pending.filter((extension) => !isApplied(extension));
    if (remaining.length < pending.length) deadline = stallDeadline();
    pending = remaining;
  }
  return pending;
};

function run([appPath, ...extensions]) {
  const isApplied = opensWith(appPath);
  const outdated = extensions.filter((extension) => !isApplied(extension));
  const appUrl = $.NSURL.fileURLWithPath(appPath);

  outdated.forEach((extension) =>
    workspace.setDefaultApplicationAtURLToOpenContentTypeCompletionHandler(
      appUrl,
      contentTypeOf(extension),
      null,
    ),
  );

  const refused = waitForPending(outdated, isApplied);
  if (refused.length > 0) {
    throw new Error(`macOS did not make ${appPath} the default app for: ${refused.join(", ")}`);
  }
  return outdated.length > 0 ? `${appPath} now opens: ${outdated.join(", ")}` : "";
}
