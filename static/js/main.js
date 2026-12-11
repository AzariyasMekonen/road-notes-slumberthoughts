(function () {
  "use strict";

  var dialog = document.getElementById("photo-lightbox");
  if (!dialog || typeof dialog.showModal !== "function") {
    return;
  }

  var img = dialog.querySelector(".lightbox-img");
  var caption = dialog.querySelector(".lightbox-caption");
  var closeBtn = dialog.querySelector(".lightbox-close");
  var lastTrigger = null;

  function openLightbox(trigger) {
    lastTrigger = trigger;
    img.src = trigger.getAttribute("data-lightbox-src") || "";
    img.alt = trigger.getAttribute("data-lightbox-alt") || "";
    caption.textContent = trigger.getAttribute("data-lightbox-caption") || "";
    dialog.showModal();
  }

  function closeLightbox() {
    if (dialog.open) {
      dialog.close();
    }
  }

  document.addEventListener("click", function (event) {
    var trigger = event.target.closest("[data-lightbox-src]");
    if (trigger) {
      openLightbox(trigger);
      return;
    }

    if (event.target === dialog) {
      closeLightbox();
    }
  });

  if (closeBtn) {
    closeBtn.addEventListener("click", closeLightbox);
  }

  dialog.addEventListener("close", function () {
    img.src = "";
    img.alt = "";
    caption.textContent = "";
    if (lastTrigger && typeof lastTrigger.focus === "function") {
      lastTrigger.focus();
      lastTrigger = null;
    }
  });
})();
