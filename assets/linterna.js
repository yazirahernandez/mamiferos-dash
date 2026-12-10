/* Efecto "linterna": la posición del cursor (o del dedo) dentro del encabezado
   se guarda en las variables CSS --mx / --my, que usa la máscara de .oculto
   para revelar las siluetas escondidas. Es solo un gancho visual. */
(function () {
  function mover(ev) {
    var hero = document.getElementById("hero");
    if (!hero) return;
    var p = ev.touches ? ev.touches[0] : ev;
    var r = hero.getBoundingClientRect();
    hero.style.setProperty("--mx", (p.clientX - r.left) + "px");
    hero.style.setProperty("--my", (p.clientY - r.top) + "px");
  }
  document.addEventListener("mousemove", mover, { passive: true });
  document.addEventListener("touchmove", mover, { passive: true });
})();
