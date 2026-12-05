"""Decision deck page script, a deck whose server stopped answering: what the page says, and what to do.

A fragment of the page script's closure (decision_deck_script.py joins HEAD + DOWN + ...), read at run time by
renderStatus, renderClosing and refreshAll in HEAD and by pump() in decision_deck_sync.py, which sets S.down once the
first queued POST has had no answer twice. Each unsent action then says the server is not answering, that the answer
is kept and sends once the server is back, and to ask the session that sent the deck to restart it; a notice over the
header bar says the same on whichever slide is open, until a tap hides it.
"""
import json

# One notice fixed over the header bar, above everything else on the page.
BANNER_STYLE = ("position:fixed;inset:0 0 auto 0;z-index:30;padding:12px 16px;background:#fdecea;color:#5c1a14;"
                "border-bottom:1px solid #e0b4ae;font:600 15px/1.4 var(--font-body)")

DOWN = f"""
  const BANNER_STYLE = {json.dumps(BANNER_STYLE)};
""" + r"""
  // The first queued POST got no answer twice (S.down): the server is gone. Every unsent action says so, and what to do.
  const FROM = (($('.from') || {}).textContent || '').trim();
  const DOWN_DO = 'Your answer is kept on this page and sends by itself once the server is back. Ask the session that sent this deck' + (FROM ? ' (' + FROM + ')' : '') + ' to restart its server.';
  const DOWN_SAY = 'Not saved: this deck\'s server is not answering. ' + DOWN_DO;
  const down = () => pill('failed', 'Not saved: server not answering') + '<span>' + esc(DOWN_DO) + '</span>';
  const unsaved = (text) => S.down ? down() : pill('unsaved', text, 'warn');
  // Over the header bar while the server is gone, whichever slide is open; a click hides it (it covers the dots) until
  // the server answers and goes away again.
  function downBanner() {
    let el = document.getElementById('down');
    if (!S.down) { S.downHidden = false; if (el) el.remove(); return; }
    if (el || S.downHidden) return;
    el = document.createElement('div'); el.id = 'down'; el.setAttribute('role', 'alert');
    el.setAttribute('style', BANNER_STYLE + ';cursor:pointer'); el.textContent = DOWN_SAY + ' (Tap or click to hide.)';
    el.addEventListener('click', () => { S.downHidden = true; el.remove(); });
    document.body.prepend(el);
  }
"""
