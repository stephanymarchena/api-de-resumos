const API_BASE = "http://127.0.0.1:8000";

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
}

let avisoDemoraTimeout = null;

function mostrarCarregando(carregando) {
  btnEnviar.disabled = carregando;
  btnSpinner.classList.toggle("hidden", !carregando);

  if (carregando) {
    btnTexto.textContent = "Lendo o capítulo...";
    avisoDemoraTimeout = setTimeout(() => {
      btnTexto.textContent = "Ainda processando (pico de demanda)...";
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
    li.innerHTML = `<span class="text-[var(--wine)] font-mono">—</span><span>${evento}</span>`;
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
  if (!usandoLink && corpo.texto.length < 50) {
    mostrarErro("O texto precisa ter pelo menos 50 caracteres.");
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
        : "Não foi possível processar essa requisição.";
      mostrarErro(detalhe);
      return;
    }

    mostrarResultado(dados);

  } catch (erro) {
    mostrarErro("Não foi possível conectar à API. Ela está rodando em http://127.0.0.1:8000?");
  } finally {
    mostrarCarregando(false);
  }
});