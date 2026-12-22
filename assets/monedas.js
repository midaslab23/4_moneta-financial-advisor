export default function ({ data, parentElement }) {
  const raiz = parentElement.querySelector('.monedas');
  if (!raiz.firstElementChild) {
    raiz.innerHTML = '<div class="pilas"></div><div class="anios" aria-hidden="true"></div><div class="clave"><span><i></i><b></b></span><span><i></i><b></b></span></div><p></p>';
    raiz.querySelectorAll('.clave b').forEach((b) => { b.style.fontWeight = 400; });
  }
  const pilas = raiz.querySelector('.pilas'), anios = raiz.querySelector('.anios');
  const ajustar = (padre, n, etiqueta) => {
    while (padre.children.length > n) padre.lastElementChild.remove();
    while (padre.children.length < n) padre.append(document.createElement(etiqueta));
  };
  ajustar(pilas, data.pilas.length, 'div');
  ajustar(anios, data.pilas.length, 'span');
  data.pilas.forEach((q, i) => {
    const pila = pilas.children[i], antes = pila.children.length, total = q.p + q.g;
    pila.className = 'pila';
    pila.title = q.detalle;
    pila.setAttribute('role', 'img');
    pila.setAttribute('aria-label', q.detalle);
    anios.children[i].textContent = q.t;
    ajustar(pila, total, 'i');
    // Solo caen las monedas nuevas: al mover una barra, las demás se quedan quietas.
    [...pila.children].forEach((m, j) => {
      m.className = (j >= q.p ? 'g' : '') + (j >= antes ? ' cae' : '');
      m.style.animationDelay = j >= antes ? `${i * 45 + (j - antes) * 28}ms` : '';
    });
  });
  const [puso, gano] = raiz.querySelectorAll('.clave b');
  puso.textContent = data.puso;
  gano.textContent = data.gano;
  raiz.querySelector('p').textContent = data.vale;
}
