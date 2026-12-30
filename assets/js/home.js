/* PetsCoolStuff, every page (the hero line and product rows are on the home page only).
   You / Dog / Cat buttons: recolour the page the way each animal roughly sees it. The dog view uses the standard
   red-green colour blindness matrix (vets compare dog colour vision to it); the cat view is the same, paler.
   Sources: https://vcahospitals.com/know-your-pet/do-dogs-see-color and https://vcahospitals.com/know-your-pet/do-cats-see-color */
(function () {
  var root = document.documentElement;
  var NAMES = ['ink', 'soft', 'grass', 'red', 'blue', 'blue-dark', 'sun', 'sky', 'night', 'mint'];
  var SAY = {
    you: 'You see an orange ball on green grass. Easy. Now press Dog.',
    dog: 'Dogs see mostly blues and yellows. That bright orange ball? It nearly melts into the lawn.',
    cat: 'Cats get softer, paler color and very little red. They notice movement far better than a bright label.'
  };
  var base = {}, css = getComputedStyle(root);
  NAMES.forEach(function (n) { base[n] = css.getPropertyValue('--' + n).trim(); });

  function lin(c) { c /= 255; return c <= .04045 ? c / 12.92 : Math.pow((c + .055) / 1.055, 2.4); }
  function out(c) {
    c = Math.min(1, Math.max(0, c));
    return Math.round(255 * (c <= .0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - .055));
  }
  function see(hex, eye) {
    var r = lin(parseInt(hex.substr(1, 2), 16)), g = lin(parseInt(hex.substr(3, 2), 16)), b = lin(parseInt(hex.substr(5, 2), 16));
    var x = .367 * r + .861 * g - .228 * b, y = .280 * r + .673 * g + .047 * b, z = -.012 * r + .043 * g + .969 * b;
    if (eye === 'cat') {
      var l = .213 * x + .715 * y + .072 * z;
      x = l + (x - l) * .5; y = l + (y - l) * .5; z = l + (z - l) * .5;
    }
    return 'rgb(' + out(x) + ',' + out(y) + ',' + out(z) + ')';
  }
  function look(eye) {
    if (eye === 'you') root.removeAttribute('data-eye'); else root.setAttribute('data-eye', eye);
    NAMES.forEach(function (n) {
      if (eye === 'you') root.style.removeProperty('--' + n);
      else if (/^#[0-9a-f]{6}$/i.test(base[n])) root.style.setProperty('--' + n, see(base[n], eye));
    });
    document.querySelectorAll('[data-look]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.dataset.look === eye)); });
    var line = document.getElementById('see');
    if (line) line.textContent = SAY[eye];
  }
  document.querySelectorAll('[data-look]').forEach(function (b) { b.addEventListener('click', function () { look(b.dataset.look); }); });

  document.querySelectorAll('[data-scroll]').forEach(function (b) {
    b.addEventListener('click', function () {
      var c = document.getElementById(b.dataset.target);
      c.scrollBy({ left: Number(b.dataset.scroll) * Math.min(c.clientWidth * .85, 900), behavior: 'smooth' });
    });
  });
  var menu = document.querySelector('.more');
  menu.addEventListener('click', function (e) { if (e.target.tagName === 'A') menu.open = false; });
})();
