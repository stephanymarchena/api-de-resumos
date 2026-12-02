const API_BASE = window.location.origin;

const form = document.getElementById("form-resumo");
const campoTexto = document.getElementById("campo-texto");
const campoLink = document.getElementById("campo-link");
const textoInput = document.getElementById("texto");
const urlInput = document.getElementById("url");
const btnEnviar = document.getElementById("btn-enviar");
const btnTexto = document.getElementById("btn-texto");
const btnSpinner = document.getElementById("btn-spinner");
const areaErro = document.getElementById("area-erro");
const textoErro = document.getElementById("texto-erro");
const areaResultado = document.getElementById("area-resultado");

let abaAtiva = "texto";

function mudarAba(aba) {
  abaAtiva = aba;
  const ehTexto = aba === "texto";

  document.getElementById("tab-texto").className =
    `focus-ring px-5 py-2.5 text-sm font-medium border-2 border-b-0 rounded-t-lg font-mono tracking-wide ${ehTexto ? "tab-active" : "tab-inactive"}`;
  document.getElementById("tab-link").className =
    `focus-ring px-5 py-2.5 text-sm font-medium border-2 border-b-0 rounded-t-lg font-mono tracking-wide ${!ehTexto ? "tab-active" : "tab-inactive"}`;

  document.getElementById("tab-texto").setAttribute("aria-selected", ehTexto);
  document.getElementById("tab-link").setAttribute("aria-selected", !ehTexto);

  campoTexto.classList.toggle("hidden", !ehTexto);
  campoLink.classList.toggle("hidden", ehTexto);
  textoInput.disabled = !ehTexto;
  textoInput.required = ehTexto;
  urlInput.disabled = ehTexto;
  urlInput.required = !ehTexto;
}

let avisoDemoraTimeout = null;

function mostrarCarregando(carregando) {
  btnEnviar.disabled = carregando;
  document.getElementById("tab-texto").disabled = carregando;
  document.getElementById("tab-link").disabled = carregando;
  btnSpinner.classList.toggle("hidden", !carregando);

  if (carregando) {
    btnTexto.textContent = "Lendo o capítulo...";
    avisoDemoraTimeout = setTimeout(() => {
      btnTexto.textContent = "Ainda processando o capítulo...";
    }, 6000);
  } else {
    btnTexto.textContent = "Resumir capítulo";
    clearTimeout(avisoDemoraTimeout);
  }
}

function mostrarErro(mensagem) {
  textoErro.textContent = mensagem;
  areaErro.classList.remove("hidden");
  areaResultado.classList.add("hidden");
}

function esconderErro() {
  areaErro.classList.add("hidden");
}

function mostrarResultado(dados) {
  document.getElementById("res-clima").textContent = dados.clima || "";
  document.getElementById("res-titulo").textContent = dados.titulo || "";
  document.getElementById("res-resumo").textContent = dados.resumo || "";

  const personagensEl = document.getElementById("res-personagens");
  personagensEl.innerHTML = "";
  (dados.personagens || []).forEach(nome => {
    const chip = document.createElement("span");
    chip.className = "chip text-xs font-medium px-3 py-1 rounded-full";
    chip.textContent = nome;
    personagensEl.appendChild(chip);
  });

  const eventosEl = document.getElementById("res-eventos");
  eventosEl.innerHTML = "";
  (dados.eventos_importantes || []).forEach(evento => {
    const li = document.createElement("li");
    li.className = "text-sm text-[var(--ink)]/85 leading-relaxed flex gap-2";
    const marcador = document.createElement("span");
    marcador.className = "text-[var(--wine)] font-mono";
    marcador.textContent = "—";
    const descricao = document.createElement("span");
    descricao.textContent = evento;
    li.append(marcador, descricao);
    eventosEl.appendChild(li);
  });

  areaResultado.classList.remove("hidden");
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  esconderErro();
  areaResultado.classList.add("hidden");

  const usandoLink = abaAtiva === "link";
  const endpoint = usandoLink ? "/resumo/link" : "/resumo";
  const corpo = usandoLink
    ? { url: urlInput.value.trim() }
    : { texto: textoInput.value.trim() };

  if (usandoLink && !corpo.url) {
    mostrarErro("Cola o link do capítulo antes de enviar.");
    return;
  }
  if (!usandoLink && (corpo.texto.length < 50 || corpo.texto.length > 200000)) {
    mostrarErro("O texto precisa ter de 50 a 200.000 caracteres.");
    return;
  }

  mostrarCarregando(true);

  try {
    const resposta = await fetch(`${API_BASE}${endpoint}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo)
    });

    const dados = await resposta.json();

    if (!resposta.ok) {
      const detalhe = typeof dados.detail === "string"
        ? dados.detail
        : "Confira os dados enviados. Use um texto de 50 a 200.000 caracteres ou um link HTTPS de uma obra ou capítulo do AO3.";
      mostrarErro(detalhe);
      return;
    }

    mostrarResultado(dados);

  } catch (erro) {
    mostrarErro("Não foi possível conectar à API. Verifique se o servidor está rodando e abra a interface pelo endereço /ler/ da API.");
  } finally {
    mostrarCarregando(false);
  }
});
