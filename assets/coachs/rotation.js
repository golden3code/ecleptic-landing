// Le modèle simplifié et sa carte des groupes sont chargés à l’approche du suivi.
// Même cadrage et mêmes lumières que sur le rendu de face utilisé sans WebGL.
const sommet = `#version 300 es
layout(location=0) in vec3 position;
layout(location=1) in vec3 normale;
layout(location=2) in vec2 uv;
uniform vec2 rotation;
out vec3 direction;
out vec3 oeil;
out vec2 coord;

vec3 orienter(vec3 p) {
  vec3 v = vec3(rotation.x*p.x + rotation.y*p.z, p.y, rotation.x*p.z - rotation.y*p.x);
  return vec3(v.x, .995004*v.y - .099833*v.z, .099833*v.y + .995004*v.z);
}
void main() {
  vec3 p = orienter(position);
  float focale = 1.0 / tan(radians(13.0));
  float d = 1.16 * focale - p.z;
  gl_Position = vec4(p.xy * vec2(2.8, 1.0) * (1500.0 / 1428.0) * focale, -p.z * 2.0, d);
  direction = orienter(normale);
  oeil = vec3(-p.xy, d);
  coord = uv;
}`;

const fragment = `#version 300 es
precision highp float;
uniform sampler2D carte;
uniform float charge[10];
in vec2 coord;
in vec3 direction;
in vec3 oeil;
out vec4 couleur;

void main() {
  vec2 zone = texture(carte, coord).rg;
  int groupe = int(round(zone.r * 255.0));
  vec3 or = vec3(250.,188.,69.);
  vec3 cuivre = vec3(184.,115.,51.);
  vec3 bord = vec3(255.,223.,148.);
  vec3 teinte = mix(vec3(252.,196.,82.), mix(or, cuivre, charge[groupe]), zone.g);

  vec3 n = normalize(direction);
  vec3 v = normalize(oeil);
  vec3 l = normalize(vec3(.35,.55,.75));
  float direct = .5 + .5 * dot(n,l);
  float indirect = .5 + .5 * dot(n,normalize(vec3(-.7,.15,.4)));
  float intensite = .52 + .58*direct*direct + .12*indirect;
  float brillance = pow(max(0.,dot(n,normalize(l+v))),28.) * .22;
  float reflet = pow(1. - clamp(dot(n,v),0.,1.),2.5) * .38;
  couleur = vec4(mix(teinte * intensite + bord * brillance, bord, reflet)/255., 1.);
}`;

function preparer(gl, donnees) {
  const programme = gl.createProgram();
  for (const [type, source] of [[gl.VERTEX_SHADER, sommet], [gl.FRAGMENT_SHADER, fragment]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source);
    gl.compileShader(shader);
    gl.attachShader(programme, shader);
    gl.deleteShader(shader);
  }
  gl.linkProgram(programme);
  if (!gl.getProgramParameter(programme, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(programme));
  gl.useProgram(programme);
  const angle = gl.getUniformLocation(programme, 'rotation');
  const charge = gl.getUniformLocation(programme, 'charge[0]');

  // Entête uint32, sommets de 14 octets (position, normale, UV), indices uint16,
  // puis carte RG à deux octets par pixel (groupe, intensité de la teinte).
  const [sommets, indices, taille] = new Uint32Array(donnees, 0, 3);
  const debutIndices = 12 + sommets * 14;
  const debutCarte = debutIndices + indices * 2;
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(donnees, 12, sommets * 14), gl.STATIC_DRAW);
  gl.vertexAttribPointer(0, 3, gl.SHORT, true, 14, 0);
  gl.vertexAttribPointer(1, 3, gl.BYTE, true, 14, 6);
  gl.vertexAttribPointer(2, 2, gl.UNSIGNED_SHORT, true, 14, 10);
  for (let i = 0; i < 3; i++) gl.enableVertexAttribArray(i);
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(donnees, debutIndices, indices), gl.STATIC_DRAW);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RG8, taille, taille, 0, gl.RG, gl.UNSIGNED_BYTE,
    new Uint8Array(donnees, debutCarte));
  // Ne jamais interpoler les identifiants de deux muscles voisins.
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
  gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.NEAREST);
  gl.enable(gl.DEPTH_TEST);
  gl.enable(gl.CULL_FACE);
  return (tour, valeurs) => {
    const radians = tour * 2 * Math.PI;
    gl.viewport(0, 0, gl.canvas.width, gl.canvas.height);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.uniform2f(angle, Math.cos(radians), Math.sin(radians));
    gl.uniform1fv(charge, valeurs);
    gl.drawElements(gl.TRIANGLES, indices, gl.UNSIGNED_SHORT, 0);
  };
}

export async function creerRotation(element) {
  const canvas = document.createElement('canvas');
  const gl = canvas.getContext('webgl2', {alpha:true, antialias:true, powerPreference:'low-power'});
  if (!gl || !window.DecompressionStream) return null;
  const reponse = await fetch(element.dataset.modele);
  if (!reponse.ok) throw new Error('Modèle du suivi indisponible');
  const flux = reponse.body.pipeThrough(new DecompressionStream('gzip'));
  const donnees = await new Response(flux).arrayBuffer();
  let tracer = preparer(gl, donnees);
  let position = 0;
  const valeurs = new Float32Array(10);
  const zones = Array.from(element.querySelectorAll('[data-zone]'), couche => couche.dataset.zone);
  element.append(canvas);

  function redessiner() {
    if (tracer) tracer(position, valeurs);
  }
  function ajuster() {
    const hauteur = Math.round(element.clientHeight * Math.min(2, window.devicePixelRatio));
    canvas.width = Math.round(hauteur * 5 / 14);
    canvas.height = hauteur;
    redessiner();
  }
  ajuster();
  if (window.ResizeObserver) new ResizeObserver(ajuster).observe(element);
  else window.addEventListener('resize', ajuster);
  canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    tracer = null;
    element.classList.remove('relief');
  });
  canvas.addEventListener('webglcontextrestored', () => {
    tracer = preparer(gl, donnees);
    redessiner();
    element.classList.add('relief');
  });
  return (tour, fatigue) => {
    position = tour;
    zones.forEach((zone, i) => { valeurs[i + 1] = fatigue[zone] || 0; });
    redessiner();
    element.classList.toggle('relief', !!tracer);
  };
}
