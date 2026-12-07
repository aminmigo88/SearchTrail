// Called in the page world. Keep this self-contained for Safari's script injection.
function searchTrailPageHook() {
  const open = window.open;
  const dispatch = EventTarget.prototype.dispatchEvent;
  const PageEvent = CustomEvent;
  const stringify = JSON.stringify;
  const doc = document;
  window.open = function (url, target, features) {
    const detail = stringify([String(url ?? ""), target == null ? "_blank" : String(target)]);
    const event = new PageEvent("searchtrail:open", { cancelable: true, detail });
    return dispatch.call(doc, event) ? open.apply(this, arguments) : null;
  };
}
