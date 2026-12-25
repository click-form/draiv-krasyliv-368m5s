/* Booking form sender. Works only after ENDPOINT is set (see backend/README.md). */
(function () {
  var ENDPOINT = "";
  if (!ENDPOINT) return;
  function init() {
    var f = document.getElementById("demo-reservation");
    if (!f) return; f.dataset.connected='yes';
    var hp = document.createElement("input");
    hp.type = "text"; hp.name = "website"; hp.tabIndex = -1; hp.autocomplete = "off";
    hp.setAttribute("aria-hidden", "true");
    hp.style.cssText = "position:absolute;left:-9999px;width:1px;height:1px;opacity:0";
    f.appendChild(hp);
    var busy = false;
    f.addEventListener("submit", function (e) {
      e.preventDefault();
      e.stopImmediatePropagation();
      if (busy) return;
      busy = true;
      var s = document.getElementById("reserve-status");
            function show(ok) {
        if (!s) return;
        s.hidden = false;
        s.textContent = ok
          ? "Дякуємо! Бронювання надіслано, ми зателефонуємо для підтвердження."
          : "Не вдалося надіслати. Спробуйте ще раз або зателефонуйте нам.";
      }
      var body = {
        name: f.elements.name.value, phone: f.elements.phone.value,
        date: f.elements.date.value, time: f.elements.time.value,
        guests: f.elements.guests ? f.elements.guests.value : "", comment: f.elements.comment ? f.elements.comment.value : "", website: hp.value
      };
      if (typeof f.basketPayload !== 'function') {busy=false;show(false);return;}
      Object.assign(body,f.basketPayload());
      if(body.mode==='pickup'){delete body.guests;if(!body.items?.length){busy=false;if(s){s.hidden=false;s.textContent='Додайте страви в меню для замовлення із собою.'}return}}
      fetch(ENDPOINT, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body)
      }).then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { show(r.ok && j.ok); if (r.ok && j.ok) {
        if(body.mode==='pickup'&&s)s.textContent='Замовлення із собою надіслано. Дочекайтеся підтвердження закладу.';
        if(body.mode==='callback'&&s)s.textContent='Запит на дзвінок передано закладу. Страви узгодьте телефоном.';
        if(body.mode==='onsite'&&s)s.textContent='Запит на бронювання надіслано. Страви оберете в закладі.';
        if(body.mode==='callback'||body.mode==='onsite') {f.elements.name.value='';f.elements.phone.value='';} else f.reset();
      } }); })
        .catch(function () { show(false); })
        .then(function () { busy = false; });
    }, true);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
})();
