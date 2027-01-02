/* Portato verbatim dal <script> inline di contatto/index.html (2026-12-30).
   Unica differenza: BOOKING_URL non e' piu' costante inline (CSP severa) ma
   attributo data-booking sul tag <script> renderizzato da base.html.
   Attribuzione interna (telemetria, niente cookie): da un articolo con CTA-A
   i link arrivano come /contatto/?ref=<slug>. Il ref finisce nell'oggetto/corpo
   del mailto, che e' la fonte di attribuzione: la call si conferma via mail.
   BOOKING_URL vuoto = blocco Prenota nascosto (niente dead link). */
(function () {
  var q = new URLSearchParams(location.search);
  var ref = q.get('ref') || q.get('utm_source') || q.get('utm_content') || '';
  var mail = document.querySelector('a[href^="mailto:ciao@carlogandolfo.it"]');
  if (mail && ref) {
    mail.href = 'mailto:ciao@carlogandolfo.it?subject=' + encodeURIComponent('[' + ref + '] Richiesta call') +
      '&body=' + encodeURIComponent('Arrivo da: ' + ref + '\n\nIl collo di bottiglia, in due righe: ');
  }
  var tag = document.querySelector('script[data-booking]');
  var BOOKING_URL = tag ? tag.getAttribute('data-booking') : '';
  var box = document.getElementById('prenota');
  var btn = document.getElementById('btn-prenota');
  if (box) {
    if (BOOKING_URL && btn) {
      btn.href = BOOKING_URL;
    } else {
      box.hidden = true;
    }
  }
})();
