const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

const script = fs.readFileSync(path.join(__dirname, "../app/frontend/script.js"), "utf8");
const resumo = {
  titulo: "Uma carta",
  resumo: "Ana encontra Bia.",
  personagens: ["Ana", "Bia"],
  eventos_importantes: ['<img src=x onerror="alert(1)">'],
  clima: "Expectativa",
};

function iniciar(fetch) {
  class Elemento {
    constructor() {
      this.value = "";
      this.textContent = "";
      this.children = [];
      this.listeners = {};
      this.attributes = {};
      this.disabled = false;
      this.required = false;
      this.classes = new Set();
      this.classList = {
        add: nome => this.classes.add(nome),
        remove: nome => this.classes.delete(nome),
        toggle: (nome, ativo) => ativo ? this.classes.add(nome) : this.classes.delete(nome),
        contains: nome => this.classes.has(nome),
      };
    }
    set innerHTML(valor) {
      assert.equal(valor, "", "Conteúdo externo deve ser renderizado como texto.");
      this.children = [];
    }
    appendChild(elemento) { this.children.push(elemento); }
    append(...elementos) { this.children.push(...elementos); }
    setAttribute(nome, valor) { this.attributes[nome] = valor; }
    addEventListener(nome, listener) { this.listeners[nome] = listener; }
  }
  const elementos = new Map();
  const elemento = id => {
    if (!elementos.has(id)) elementos.set(id, new Elemento());
    return elementos.get(id);
  };
  elemento("url").disabled = true;
  elemento("texto").required = true;
  const contexto = {
    document: { getElementById: elemento, createElement: () => new Elemento() },
    window: { location: { origin: "http://localhost:8123" } },
    fetch,
    setTimeout: () => 1,
    clearTimeout: () => {},
  };
  vm.runInNewContext(script, contexto);
  return {
    elemento,
    contexto,
    enviar: () => elemento("form-resumo").listeners.submit({ preventDefault() {} }),
  };
}

test("a aba desativa o campo oculto para não bloquear o formulário", () => {
  const app = iniciar();
  app.contexto.mudarAba("link");
  assert.equal(app.elemento("texto").disabled, true);
  assert.equal(app.elemento("url").disabled, false);
  assert.equal(app.elemento("url").required, true);
  app.contexto.mudarAba("texto");
  assert.equal(app.elemento("url").disabled, true);
  assert.equal(app.elemento("texto").required, true);
});

test("envia texto para a mesma origem e exibe HTML gerado como texto", async () => {
  const chamadas = [];
  const app = iniciar(async (url, opcoes) => {
    chamadas.push({ url, corpo: JSON.parse(opcoes.body) });
    return { ok: true, json: async () => resumo };
  });
  app.elemento("texto").value = " " + "a".repeat(60) + " ";
  await app.enviar();
  assert.deepEqual(chamadas, [{
    url: "http://localhost:8123/resumo", corpo: { texto: "a".repeat(60) },
  }]);
  const evento = app.elemento("res-eventos").children[0].children[1];
  assert.equal(evento.textContent, resumo.eventos_importantes[0]);
  assert.equal(app.elemento("res-titulo").textContent, resumo.titulo);
  assert.equal(app.elemento("btn-enviar").disabled, false);
  assert.equal(app.elemento("tab-link").disabled, false);
  assert.equal(app.elemento("area-resultado").classList.contains("hidden"), false);
});

test("envia a URL pelo endpoint de link", async () => {
  const app = iniciar(async (url, opcoes) => {
    assert.equal(url, "http://localhost:8123/resumo/link");
    assert.equal(JSON.parse(opcoes.body).url, "https://archiveofourown.org/works/123");
    return { ok: true, json: async () => resumo };
  });
  app.contexto.mudarAba("link");
  app.elemento("url").value = "https://archiveofourown.org/works/123";
  await app.enviar();
});

test("texto curto é rejeitado sem chamada HTTP", async () => {
  const app = iniciar(() => assert.fail("Texto inválido não deve ser enviado."));
  app.elemento("texto").value = "curto";
  await app.enviar();
  assert.match(app.elemento("texto-erro").textContent, /50/);
});

test("mostra o erro retornado pela API", async () => {
  const app = iniciar(async () => ({
    ok: false, json: async () => ({ detail: "O modelo demorou demais." }),
  }));
  app.elemento("texto").value = "a".repeat(60);
  await app.enviar();
  assert.equal(app.elemento("texto-erro").textContent, "O modelo demorou demais.");
  assert.equal(app.elemento("btn-enviar").disabled, false);
});

test("recupera o formulário depois de uma falha de rede", async () => {
  const app = iniciar(async () => { throw new Error("offline"); });
  app.elemento("texto").value = "a".repeat(60);
  await app.enviar();
  assert.match(app.elemento("texto-erro").textContent, /conectar/);
  assert.equal(app.elemento("btn-enviar").disabled, false);
  assert.equal(app.elemento("tab-texto").disabled, false);
});
