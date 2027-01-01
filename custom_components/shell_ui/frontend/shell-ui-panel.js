/* Shell UI panel. No dependencies and no build step. */

const PT = {
  new: "Novo script", import: "Importar do YAML", search: "Buscar", archivedList: "Arquivados",
  empty: "Nenhum script ainda", emptyHint: "Crie o primeiro ou importe os shell_command que já estão no YAML.",
  noMatch: "Nada encontrado.", pick: "Escolha um script na lista.",
  tabScript: "Script", tabRuns: "Execuções",
  name: "Nome", description: "Descrição", interpreter: "Interpretador", content: "Conteúdo",
  command: "Comando com template", missing: "não instalado",
  hintScript: "Roda dentro do Home Assistant, na pasta /config. Os parâmetros chegam como variáveis: $nome.",
  hintPython: "Roda dentro do Home Assistant, na pasta /config. Leia os parâmetros com os.environ[\"nome\"].",
  hintCommand: "Uma linha, sem pipes nem redirecionamento. Aceita templates nos argumentos, como o shell_command.",
  fields: "Parâmetros", addField: "Adicionar parâmetro", fieldName: "nome", fieldDefault: "valor padrão",
  required: "Obrigatório", removeField: "Remover parâmetro",
  options: "Opções", timeout: "Tempo limite em segundos (0 = sem limite)", icon: "Ícone",
  parallel: "Permitir execuções simultâneas", confirm: "Pedir confirmação ao executar pelo painel",
  usage: "Como usar", usageAction: "Ação", usageButton: "Botão", copy: "Copiar", copied: "Copiado",
  versions: "Versões anteriores", loadVersion: "Carregar no editor", versionLoaded: "Versão carregada. Salve para aplicar.",
  save: "Salvar", saved: "Salvo", run: "Executar", saveRun: "Salvar e executar", stop: "Interromper",
  archive: "Arquivar", restore: "Restaurar", archivedNote: "Arquivado: a ação e o botão estão desativados.",
  back: "Voltar", running: "Executando", ok: "Concluído", error: "Erro", timeoutS: "Tempo esgotado", stopped: "Interrompido",
  never: "Nunca executado", noRuns: "Nenhuma execução ainda.",
  code: "código", noOutput: "Sem saída", truncated: "Saída longa: só o final foi guardado.", stderr: "Erros (stderr)",
  panel: "painel", action: "ação", button: "botão",
  discard: "Descartar as alterações não salvas?", discardYes: "Descartar", cancel: "Cancelar",
  archiveAsk: "Arquivar este script? Automações que usam a ação dele vão falhar. Dá para restaurar depois.",
  runAsk: "Executar este script agora?",
  importTitle: "Importar do YAML", importNone: "Nenhum shell_command encontrado no YAML.",
  importHint: "Os comandos são copiados e o YAML não é alterado. Depois, troque shell_command.nome por shell_ui.nome nas automações.",
  delete: "Excluir", deleted: "Excluído",
  deleteAsk: "Excluir {name} para sempre? O script, as versões anteriores, o histórico e o botão serão apagados. Não dá para desfazer.",
  recovered: "Rascunho não salvo recuperado.",
  syntaxTitle: "Erro de sintaxe", syntaxFix: "Corrigir", syntaxSave: "Salvar assim mesmo",
  notify: "Notificar no Home Assistant se falhar", notifyHint: "A notificação mostra o final da saída a todos os usuários.",
  keep_output: "Guardar a saída após reiniciar", keepHint: "Guarda até 16 KB por execução em /config/.storage, que entra nos backups. Evite se o script mostrar senhas.",
  outputLost: "A saída desta execução não foi guardada. Ligue Guardar a saída após reiniciar para manter as próximas.",
  more: "Mais opções", select: "Selecionar vários", selectAll: "Selecionar todos", selected: "selecionados", edit: "Editar",
  bulkTitle: "Editar {n} scripts", bulkOne: "Editar 1 script", keep: "Não mudar", yes: "Sim", no: "Não", bulkTimeout: "Deixe vazio para não mudar",
  apply: "Aplicar",
  export: "Exportar", exportHint: "O arquivo inclui o conteúdo dos scripts. Se houver senhas neles, não publique.", download: "Baixar arquivo",
  importFile: "Importar de arquivo", fileHint: "Os scripts são só salvos, nada é executado. Importe apenas arquivos em que você confia. Ao substituir um script, o conteúdo anterior fica nas versões dele.", fileReplace: "já existe, será substituído se marcado",
  ssh: "Conexões SSH", sshMissing: "O cliente SSH não está instalado neste Home Assistant.",
  sshIntro: "Chaves e hosts ficam em {dir}, que sobrevive às atualizações do Home Assistant.",
  sshKey: "Chave", sshNoKey: "Crie uma chave para o Home Assistant se identificar nos servidores.", sshCreateKey: "Criar chave",
  sshAuthorize: "Adicione esta chave pública a ~/.ssh/authorized_keys em cada servidor.", sshNoPublic: "O arquivo .pub desta chave não foi encontrado.",
  sshOpenKey: "Outros usuários podem ler esta chave, e o SSH vai recusá-la. Corrija com: chmod 600 {path}",
  sshHosts: "Hosts conhecidos", sshNoHosts: "Nenhum host conhecido ainda.", sshAdd: "Adicionar host", sshHost: "Host ou IP", sshPort: "Porta", sshUser: "Usuário",
  sshHidden: "Entradas com nome oculto (hash): {n}. Não dá para listar, mas continuam valendo.",
  sshTemporary: "Entradas que estão só em ~/.ssh: {n}. Elas se perdem quando o Home Assistant é atualizado.", sshKeep: "Copiar para /config", sshTemp: "temporário",
  sshAliases: "Do arquivo config", next: "Continuar", close: "Fechar", sshTest: "Testar", sshTesting: "Conectando...",
  sshVerify: "Compare com a impressão digital mostrada no próprio servidor:", sshTrust: "Confiar", sshAlready: "Este host já é conhecido e a chave confere.",
  sshChangedTitle: "A chave deste host mudou", sshReplace: "Substituir",
  sshChangedText: "Isso é esperado se o servidor foi reinstalado. Se não foi, outra máquina pode estar no lugar dele: não substitua. A chave antiga fica comentada no arquivo.",
  sshOk: "Conectou", sshUse: "Criar script com este host",
  sshR_changed: "A chave do host mudou. Use Adicionar host para comparar e substituir.", sshR_unknown_host: "Host ainda não confiável em /config. Use Adicionar host.",
  sshR_open_key: "O SSH recusou a chave porque outros usuários podem lê-la.", sshR_denied: "O servidor recusou a chave. Confira o usuário e o authorized_keys.",
  sshR_resolve: "O nome do host não foi encontrado.", sshR_refused: "O host respondeu, mas não há SSH nesta porta.", sshR_unreachable: "O host não respondeu.", sshR_closed: "O servidor fechou a conexão. Se a chave acabou de ser recusada, ele pode bloquear novas tentativas por um tempo: espere um minuto e teste de novo.",
  sshR_other: "A conexão falhou.",
  secrets: "Segredos", secretsHint: "Vêm do secrets.yaml como variáveis, por exemplo $senha_nas. O valor nunca é salvo no script e aparece como *** na saída.",
  addSecret: "Adicionar segredo", removeSecret: "Remover segredo", secret: "Segredo", variable: "variável", secretPick: "Escolha", secretGone: "não está no secrets.yaml", noSecrets: "O secrets.yaml está vazio ou não existe.",
  duplicate: "Duplicar", copyOf: "{name} (cópia)", copyHint: "Cópia ainda não salva. Mude o nome e o que for diferente.",
  sensor: "Criar um sensor com o resultado", sensorHint: "O valor é a última linha da saída da última execução que deu certo. Todos os usuários podem ver.", unit: "Unidade do sensor, como % ou GB (preencha se o resultado for um número)", usageSensor: "Sensor",
  diffSame: "Igual ao script atual.", diffHint: "Comparada com o editor: − só nesta versão, + só no atual.", diffSkip: "Mostrar mais {n} linhas iguais", interpreterWas: "Interpretador desta versão:",
  importGo: "Importar", already: "já existe", failed: "Não deu certo",
};
const EN = {
  new: "New script", import: "Import from YAML", search: "Search", archivedList: "Archived",
  empty: "No scripts yet", emptyHint: "Create the first one or import the shell_command entries already in your YAML.",
  noMatch: "Nothing found.", pick: "Choose a script from the list.",
  tabScript: "Script", tabRuns: "Runs",
  name: "Name", description: "Description", interpreter: "Interpreter", content: "Content",
  command: "Command with template", missing: "not installed",
  hintScript: "Runs inside Home Assistant, in /config. Parameters arrive as variables: $name.",
  hintPython: "Runs inside Home Assistant, in /config. Read parameters with os.environ[\"name\"].",
  hintCommand: "One line, no pipes or redirects. Accepts templates in the arguments, like shell_command.",
  fields: "Parameters", addField: "Add parameter", fieldName: "name", fieldDefault: "default value",
  required: "Required", removeField: "Remove parameter",
  options: "Options", timeout: "Timeout in seconds (0 = no limit)", icon: "Icon",
  parallel: "Allow simultaneous runs", confirm: "Ask before running from the panel",
  usage: "How to use", usageAction: "Action", usageButton: "Button", copy: "Copy", copied: "Copied",
  versions: "Previous versions", loadVersion: "Load in editor", versionLoaded: "Version loaded. Save to apply.",
  save: "Save", saved: "Saved", run: "Run", saveRun: "Save and run", stop: "Stop",
  archive: "Archive", restore: "Restore", archivedNote: "Archived: its action and button are disabled.",
  back: "Back", running: "Running", ok: "Finished", error: "Error", timeoutS: "Timed out", stopped: "Stopped",
  never: "Never run", noRuns: "No runs yet.",
  code: "code", noOutput: "No output", truncated: "Long output: only the end was kept.", stderr: "Errors (stderr)",
  panel: "panel", action: "action", button: "button",
  discard: "Discard unsaved changes?", discardYes: "Discard", cancel: "Cancel",
  archiveAsk: "Archive this script? Automations that use its action will fail. You can restore it later.",
  runAsk: "Run this script now?",
  importTitle: "Import from YAML", importNone: "No shell_command found in the YAML.",
  importHint: "Commands are copied and the YAML is not changed. Then replace shell_command.name with shell_ui.name in your automations.",
  delete: "Delete", deleted: "Deleted",
  deleteAsk: "Delete {name} forever? The script, its previous versions, its history and its button will be erased. This cannot be undone.",
  recovered: "Unsaved draft recovered.",
  syntaxTitle: "Syntax error", syntaxFix: "Fix it", syntaxSave: "Save anyway",
  notify: "Notify in Home Assistant if it fails", notifyHint: "The notification shows the end of the output to every user.",
  keep_output: "Keep the output after a restart", keepHint: "Keeps up to 16 KB per run in /config/.storage, which is included in backups. Avoid it if the script shows passwords.",
  outputLost: "The output of this run was not kept. Turn on Keep the output after a restart to keep the next ones.",
  more: "More options", select: "Select several", selectAll: "Select all", selected: "selected", edit: "Edit",
  bulkTitle: "Edit {n} scripts", bulkOne: "Edit 1 script", keep: "Do not change", yes: "Yes", no: "No", bulkTimeout: "Leave empty to keep the current one",
  apply: "Apply",
  export: "Export", exportHint: "The file includes the content of the scripts. If they contain passwords, do not publish it.", download: "Download file",
  importFile: "Import from file", fileHint: "Scripts are only saved, nothing runs. Import only files you trust. When a script is replaced, its previous content stays in its versions.", fileReplace: "already exists, replaced if selected",
  ssh: "SSH connections", sshMissing: "The SSH client is not installed in this Home Assistant.",
  sshIntro: "Keys and hosts are kept in {dir}, which survives Home Assistant updates.",
  sshKey: "Key", sshNoKey: "Create a key so that Home Assistant can identify itself to your servers.", sshCreateKey: "Create key",
  sshAuthorize: "Add this public key to ~/.ssh/authorized_keys on each server.", sshNoPublic: "The .pub file of this key was not found.",
  sshOpenKey: "Other users can read this key, so SSH will refuse it. Fix it with: chmod 600 {path}",
  sshHosts: "Known hosts", sshNoHosts: "No known hosts yet.", sshAdd: "Add host", sshHost: "Host or IP", sshPort: "Port", sshUser: "User",
  sshHidden: "Entries with a hidden (hashed) name: {n}. They cannot be listed, but still work.",
  sshTemporary: "Entries that are only in ~/.ssh: {n}. They are lost when Home Assistant is updated.", sshKeep: "Copy to /config", sshTemp: "temporary",
  sshAliases: "From the config file", next: "Continue", close: "Close", sshTest: "Test", sshTesting: "Connecting...",
  sshVerify: "Compare with the fingerprint shown on the server itself:", sshTrust: "Trust", sshAlready: "This host is already known and its key matches.",
  sshChangedTitle: "The key of this host has changed", sshReplace: "Replace",
  sshChangedText: "This is expected if the server was reinstalled. If it was not, another machine may be in its place: do not replace it. The old key stays in the file as a comment.",
  sshOk: "Connected", sshUse: "Create a script with this host",
  sshR_changed: "The host key has changed. Use Add host to compare and replace it.", sshR_unknown_host: "This host is not trusted in /config yet. Use Add host.",
  sshR_open_key: "SSH refused the key because other users can read it.", sshR_denied: "The server refused the key. Check the user and authorized_keys.",
  sshR_resolve: "The host name was not found.", sshR_refused: "The host answered, but there is no SSH on this port.", sshR_unreachable: "The host did not answer.", sshR_closed: "The server closed the connection. If the key was just refused, it may block new attempts for a while: wait a minute and test again.",
  sshR_other: "The connection failed.",
  secrets: "Secrets", secretsHint: "They come from secrets.yaml as variables, such as $nas_password. The value is never saved in the script and shows as *** in the output.",
  addSecret: "Add secret", removeSecret: "Remove secret", secret: "Secret", variable: "variable", secretPick: "Choose", secretGone: "not in secrets.yaml", noSecrets: "secrets.yaml is empty or does not exist.",
  duplicate: "Duplicate", copyOf: "{name} (copy)", copyHint: "This copy is not saved yet. Change the name and whatever is different.",
  sensor: "Create a sensor with the result", sensorHint: "The value is the last line of the output of the last run that worked. Every user can see it.", unit: "Unit of the sensor, such as % or GB (fill in if the result is a number)", usageSensor: "Sensor",
  diffSame: "Same as the current script.", diffHint: "Compared with the editor: − only in this version, + only in the current one.", diffSkip: "Show {n} more equal lines", interpreterWas: "Interpreter of this version:",
  importGo: "Import", already: "already exists", failed: "That didn't work",
};

/** Create an element. Text is always inserted as text, never as HTML. */
function h(tag, props, ...children) {
  const el = document.createElement(tag);
  for (const [key, value] of Object.entries(props || {})) {
    if (value === undefined || value === null || value === false) continue;
    if (key.startsWith("on") && typeof value === "function") el.addEventListener(key.slice(2), value);
    else if (key in el && key !== "list") el[key] = value;
    else el.setAttribute(key, value === true ? "" : value);
  }
  el.append(...children.flat().filter((c) => c !== null && c !== undefined && c !== false));
  return el;
}
const icon = (name) => h("ha-icon", { icon: name, "aria-hidden": "true" });

/* ------------------------------------------------------------- highlighting */

const SHELL_WORDS = new Set("if then elif else fi for while until do done case esac in function select return exit break continue local export readonly declare set unset shift trap source eval exec".split(" "));
const PYTHON_WORDS = new Set("and as assert async await break class continue def del elif else except finally for from global if import in is lambda nonlocal not or pass raise return try while with yield True False None".split(" "));
// Coloring is redone on every key, so it is skipped in very long scripts
const MAX_COLORED = 30000;

const SHELL = /(<<-?[ \t]*(['"]?)(\w+)\2[\s\S]*?\n[ \t]*\3(?=\n|$))|('[^']*'?)|("(?:\\[\s\S]|[^"\\])*"?)|(\\[\s\S])|(\$(?:\{[^}\n]*\}?|\w+|[@*#?$!-]))|(#[^\n]*)|([A-Za-z_][\w-]*)|(\d+)/g;
const PYTHON = /([rbfuRBFU]{0,2}(?:"""[\s\S]*?(?:"""|$)|'''[\s\S]*?(?:'''|$)|"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?))|(#[^\n]*)|([A-Za-z_]\w*)|(\d[\w.]*)/g;
const TEMPLATE = /(\{\{[\s\S]*?(?:\}\}|$)|\{%[\s\S]*?(?:%\}|$))|(\{#[\s\S]*?(?:#\}|$))|('[^'\n]*'?|"[^"\n]*"?)/g;
const IN_QUOTES = /\\[\s\S]|(\$(?:\{[^}\n]*\}?|\w+|[@*#?$!-]))/g;

/** Splits the code into [text, kind] pieces. Joined, they are the code again. */
function tokenize(code, interpreter) {
  const out = [];
  const add = (text, kind) => text && out.push([text, kind]);
  const scan = (regex, text, visit) => {
    let end = 0;
    regex.lastIndex = 0;
    for (let m; (m = regex.exec(text)); end = regex.lastIndex) {
      add(text.slice(end, m.index), "");
      visit(m);
    }
    add(text.slice(end), "");
  };
  if (code.length > MAX_COLORED) return [[code, ""]];
  if (interpreter === "python3") {
    scan(PYTHON, code, (m) => add(m[0], m[1] ? "str" : m[2] ? "com" : m[4] ? "num" : PYTHON_WORDS.has(m[0]) ? "key" : ""));
  } else if (interpreter === "command") {
    scan(TEMPLATE, code, (m) => add(m[0], m[1] ? "var" : m[2] ? "com" : "str"));
  } else {
    scan(SHELL, code, (m) => {
      const before = code[m.index - 1];
      if (m[5]) {
        // Variables also work inside double quotes
        let end = 0;
        for (const v of m[5].matchAll(IN_QUOTES)) {
          if (!v[1]) continue;
          add(m[5].slice(end, v.index), "str");
          add(v[1], "var");
          end = v.index + v[1].length;
        }
        add(m[5].slice(end), "str");
      } else if (m[8] && before && !/[\s;&|()]/.test(before)) {
        add("#", ""); // as in a#b, which is not a comment
        SHELL.lastIndex = m.index + 1;
      } else {
        const word = m[9] && SHELL_WORDS.has(m[9]) && (!before || /[\s;&|()]/.test(before));
        add(m[0], m[1] || m[4] ? "str" : m[7] ? "var" : m[8] ? "com" : word ? "key" : m[10] ? "num" : "");
      }
    });
  }
  return out;
}

/** Line comparison: a list of ["=" | "-" | "+", line]. */
function diffLines(before, after) {
  const a = before.split("\n");
  const b = after.split("\n");
  let start = 0;
  while (start < a.length && start < b.length && a[start] === b[start]) start++;
  let end = 0;
  while (end < a.length - start && end < b.length - start && a[a.length - 1 - end] === b[b.length - 1 - end]) end++;
  const x = a.slice(start, a.length - end);
  const y = b.slice(start, b.length - end);
  const out = a.slice(0, start).map((line) => ["=", line]);
  if (x.length * y.length > 4e6) {
    // Too much to compare line by line: one block replaced by another
    out.push(...x.map((line) => ["-", line]), ...y.map((line) => ["+", line]));
  } else {
    const w = y.length + 1;
    const t = new Uint32Array((x.length + 1) * w); // longest common part from i, j on
    for (let i = x.length - 1; i >= 0; i--)
      for (let j = y.length - 1; j >= 0; j--)
        t[i * w + j] = x[i] === y[j] ? t[(i + 1) * w + j + 1] + 1 : Math.max(t[(i + 1) * w + j], t[i * w + j + 1]);
    let i = 0;
    let j = 0;
    while (i < x.length || j < y.length) {
      if (i < x.length && j < y.length && x[i] === y[j]) out.push(["=", x[i++]]), j++;
      else if (i < x.length && (j === y.length || t[(i + 1) * w + j] >= t[i * w + j + 1])) out.push(["-", x[i++]]);
      else out.push(["+", y[j++]]);
    }
  }
  return out.concat(a.slice(a.length - end).map((line) => ["=", line]));
}

const CSS = `
:host { display:block; height:calc(100dvh - var(--safe-area-inset-top,0px) - var(--safe-area-inset-bottom,0px)); color:var(--primary-text-color); background:var(--primary-background-color);
  font-family:var(--ha-font-family-body, Roboto, system-ui, sans-serif); font-size:15px; line-height:1.45; }
* { box-sizing:border-box; }
[hidden] { display:none !important; }
.app { display:flex; flex-direction:column; height:100%; }
header { display:flex; align-items:center; gap:4px; height:var(--header-height,56px); padding:0 8px; flex:none;
  background:var(--app-header-background-color,var(--primary-color)); color:var(--app-header-text-color,#fff);
  border-bottom:var(--app-header-border-bottom,none); }
header h1 { flex:1; margin:0 8px; font-size:20px; font-weight:400; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
.body { flex:1; min-height:0; display:grid; grid-template-columns:minmax(300px,360px) 1fr; grid-template-rows:minmax(0,1fr); }
.pane { min-width:0; min-height:0; overflow:auto; }
.list { border-right:1px solid var(--divider-color); padding:12px 12px 24px; }
.detail { display:flex; flex-direction:column; overflow:hidden; }
.scroll { flex:1; min-height:0; overflow:auto; padding:16px; }
.inner { max-width:880px; margin:0 auto; display:flex; flex-direction:column; gap:18px; }
button { font:inherit; color:inherit; background:none; border:0; cursor:pointer; }
button:disabled { opacity:.45; cursor:default; }
:focus-visible { outline:2px solid var(--primary-color); outline-offset:2px; }
.ib { width:44px; height:44px; flex:none; display:inline-grid; place-items:center; border-radius:50%; }
.ib:hover:not(:disabled) { background:color-mix(in srgb, currentColor 10%, transparent); }
.btn { min-height:44px; padding:0 18px; border-radius:22px; font-weight:500; display:inline-flex; align-items:center;
  justify-content:center; gap:8px; border:1px solid var(--divider-color); white-space:nowrap; }
a.btn { text-decoration:none; }
.btn.main { background:var(--primary-color); color:var(--text-primary-color,#fff); border-color:transparent; }
.btn.bad { color:var(--error-color); border-color:currentColor; }
.btn ha-icon { --mdc-icon-size:20px; }
input[type=text], input[type=number], input[type=search], select, textarea { width:100%; font:inherit; font-size:16px;
  color:inherit; background:var(--card-background-color); border:1px solid var(--input-outlined-idle-border-color,var(--divider-color));
  border-radius:8px; padding:10px 12px; min-height:44px; }
textarea { font-family:var(--ha-font-family-code,ui-monospace,Menlo,Consolas,monospace); font-size:14px; line-height:1.5;
  min-height:300px; resize:vertical; white-space:pre; overflow:auto; tab-size:2; }
label.f { display:flex; flex-direction:column; gap:6px; font-size:14px; color:var(--secondary-text-color); }
label.f > * { color:var(--primary-text-color); }
label.c { display:flex; align-items:center; gap:10px; min-height:44px; }
label.c input { width:20px; height:20px; flex:none; accent-color:var(--primary-color); }
.hint, label.f > .hint { margin:0; font-size:13px; color:var(--secondary-text-color); }
h2 { margin:0; font-size:16px; font-weight:500; }
section { display:flex; flex-direction:column; gap:10px; }
.two { display:grid; grid-template-columns:2fr 1fr; gap:14px; }
.tools { display:flex; gap:8px; margin-bottom:12px; }
.tools input { flex:1; min-width:0; }
.row { display:flex; align-items:center; gap:4px; border-radius:12px; }
.row:hover, .row.on { background:var(--card-background-color); }
.row.on { box-shadow:inset 0 0 0 1px var(--primary-color); }
.open { flex:1; min-width:0; min-height:64px; display:flex; align-items:center; gap:14px; text-align:left; padding:8px 4px 8px 12px; }
.open > ha-icon { color:var(--state-icon-color,var(--secondary-text-color)); flex:none; }
.open span { min-width:0; } .open b { display:block; font-weight:500; overflow-wrap:anywhere; }
.st { font-size:13px; color:var(--secondary-text-color); }
.st.running { color:var(--info-color,var(--primary-color)); }
.st.error, .st.timeout { color:var(--error-color); }
.pickrow { min-height:52px; padding:8px 12px; gap:14px; } .pickrow b { font-weight:500; overflow-wrap:anywhere; min-width:0; }
.pickrow input { width:20px; height:20px; flex:none; accent-color:var(--primary-color); }
.pick { position:sticky; bottom:0; display:flex; align-items:center; gap:4px; margin-top:12px; padding:6px; border-radius:16px;
  background:var(--card-background-color); border:1px solid var(--divider-color); }
.pick span { flex:1; min-width:0; } .pick .btn { padding:0 14px; }
.item { width:100%; min-height:52px; display:flex; align-items:center; gap:14px; text-align:left; }
.group { margin:18px 12px 4px; font-size:13px; color:var(--secondary-text-color); }
.blank { padding:40px 16px; text-align:center; color:var(--secondary-text-color); display:flex; flex-direction:column; gap:14px; align-items:center; }
.blank p { margin:0; max-width:36ch; }
.tabs { display:flex; flex:none; border-bottom:1px solid var(--divider-color); padding:0 8px; }
.tabs button { min-height:48px; padding:0 16px; border-bottom:2px solid transparent; color:var(--secondary-text-color); }
.tabs button[aria-selected=true] { color:var(--primary-text-color); border-color:var(--primary-color); }
.bar { flex:none; display:flex; gap:8px; justify-content:flex-end; padding:10px 16px;
  border-top:1px solid var(--divider-color); background:var(--card-background-color); }
.field { display:grid; grid-template-columns:1fr 1fr auto auto; gap:8px; align-items:center; }
.field.secret { grid-template-columns:minmax(0,1fr) minmax(0,1fr) auto; }
.field.secret p { grid-column:1/-1; } p.hint.bad { color:var(--error-color); }
.code { display:flex; align-items:center; gap:4px; }
.code code { flex:1; min-width:0; overflow-wrap:anywhere; font-family:var(--ha-font-family-code,ui-monospace,monospace); font-size:14px; }
.code small { width:52px; color:var(--secondary-text-color); font-size:13px; }
pre { margin:0; padding:12px; border-radius:8px; background:var(--card-background-color); border:1px solid var(--divider-color);
  font-family:var(--ha-font-family-code,ui-monospace,monospace); font-size:13px; line-height:1.5; white-space:pre;
  max-height:60vh; overflow:auto; }
pre.wrap { white-space:pre-wrap; overflow-wrap:anywhere; }
pre.err { border-color:var(--error-color); }
.run { width:100%; min-height:48px; padding:8px 0; display:flex; align-items:center; gap:10px; text-align:left;
  border-top:1px solid var(--divider-color); }
.run span:last-child { margin-left:auto; text-align:right; }
.msg { flex:none; display:flex; align-items:center; gap:8px; padding:10px 16px; background:var(--error-color); color:#fff; }
.msg.good { background:var(--success-color,#2e7d32); } .msg span { flex:1; }
dialog { border:0; border-radius:20px; padding:22px; width:min(440px,calc(100vw - 32px)); max-height:80vh; overflow:auto;
  background:var(--card-background-color); color:var(--primary-text-color); }
dialog::backdrop { background:rgba(0,0,0,.5); }
dialog p { margin:0 0 14px; } dialog h2 { margin-bottom:10px; }
.acts { display:flex; flex-wrap:wrap; justify-content:flex-end; gap:8px; margin-top:18px; }
.acts.start { justify-content:flex-start; margin-top:0; }
.host { display:flex; align-items:center; gap:10px; min-height:60px; border-top:1px solid var(--divider-color); }
.host > span { flex:1; min-width:0; overflow-wrap:anywhere; } .host b { display:block; font-weight:500; }
.note { display:flex; flex-direction:column; align-items:flex-start; gap:10px; padding:14px; border-radius:12px; border:1px solid var(--warning-color,#ffa600); }
.note p { margin:0; } p.bad { color:var(--error-color); } p.good { color:var(--success-color,#2e7d32); font-weight:500; }
.inner + div p { margin:14px 0 8px; } .finger { display:flex; flex-direction:column; } .finger code { overflow-wrap:anywhere; font-family:var(--ha-font-family-code,ui-monospace,monospace); font-size:14px; }
.cand { overflow-wrap:anywhere; min-width:0; } .cand small { display:block; color:var(--secondary-text-color); font-family:ui-monospace,monospace; }
:host { --c-key:#7b1fa2; --c-str:#1b6e2d; --c-var:#a34700; --c-com:#616b75; --c-num:#0b5cad; }
:host([dark]) { --c-key:#d2a8ff; --c-str:#7ee787; --c-var:#ffab70; --c-com:#9aa4af; --c-num:#79c0ff; }
.editor { display:flex; align-items:flex-start; min-height:300px; height:340px; overflow:auto; resize:vertical; position:relative;
  background:var(--card-background-color); border:1px solid var(--input-outlined-idle-border-color,var(--divider-color)); border-radius:8px; }
.editor:focus-within { outline:2px solid var(--primary-color); outline-offset:1px; }
.editor pre, .editor textarea { margin:0; padding:10px 12px; border:0; border-radius:0; background:none; max-height:none; overflow:hidden; white-space:pre;
  overflow-wrap:normal; tab-size:2; letter-spacing:0; font-family:var(--ha-font-family-code,ui-monospace,Menlo,Consolas,monospace); font-size:14px; line-height:21px; }
.editor .nums { position:sticky; left:0; z-index:1; flex:none; min-height:100%; padding:10px 8px; text-align:right; color:var(--secondary-text-color);
  background:var(--card-background-color); border-right:1px solid var(--divider-color); user-select:none; -webkit-user-select:none; }
.editor .layer { position:relative; flex:1 0 auto; min-height:100%; }
.editor .layer pre { min-height:100%; pointer-events:none; }
.editor textarea { position:absolute; inset:0; width:100%; height:100%; min-height:0; resize:none; outline:none; color:transparent; caret-color:var(--primary-text-color); }
.editor textarea::selection { background:color-mix(in srgb, var(--primary-color) 35%, transparent); color:transparent; }
.key { color:var(--c-key); } .str { color:var(--c-str); } .var { color:var(--c-var); } .com { color:var(--c-com); font-style:normal; } .num { color:var(--c-num); }
.diff { border:1px solid var(--divider-color); border-radius:8px; overflow:auto; max-height:60vh; background:var(--card-background-color);
  font-family:var(--ha-font-family-code,ui-monospace,monospace); font-size:13px; line-height:1.5; }
.diff > div { min-width:max-content; }
.diff code { display:block; white-space:pre; padding:0 12px; font:inherit; }
.diff .del { background:color-mix(in srgb, var(--error-color) 16%, transparent); } .diff .ins { background:color-mix(in srgb, var(--success-color,#2e7d32) 18%, transparent); }
.diff button { display:block; width:100%; min-height:40px; padding:0 12px; text-align:left; color:var(--secondary-text-color); font-size:13px; }
@media (max-width:869px) {
  .body { grid-template-columns:1fr; } .list { border:0; }
  .app[data-view=list] .detail, .app[data-view=detail] .list { display:none; }
  .two { grid-template-columns:1fr; }
  .field:not(.secret) { grid-template-columns:1fr 1fr; padding-bottom:8px; border-bottom:1px solid var(--divider-color); }
  .field .ib { justify-self:end; }
}
@media (min-width:870px) { .backbtn { display:none; } }
`;

class ShellUiPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._state = null;
    this._sel = null; // id of the open script; "" = new
    this._draft = null;
    this._clean = "";
    this._tab = "script";
    this._runId = null;
    this._detail = null;
    this._query = "";
    this._values = {};
    this._page = null; // "ssh" while its page is open
    this._picked = null; // Set of ids while selecting several
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    this.toggleAttribute("dark", !!hass.themes?.darkMode);
    if (this._menu) this._menu.hass = hass;
    if (first && this.isConnected) this._start();
  }
  set narrow(value) {
    this._narrow = value;
    if (this._menu) this._menu.narrow = value;
  }

  connectedCallback() {
    if (this._hass) this._start();
  }
  disconnectedCallback() {
    this._unsub?.then((u) => u(), () => {});
    this._unsub = null;
    clearTimeout(this._poll);
    clearInterval(this._clock);
  }

  t(key) {
    return ((this._hass?.language || "").startsWith("pt") ? PT : EN)[key];
  }

  _start() {
    if (this._unsub) return;
    if (!this._app) this._build();
    this._unsub = this._hass.connection.subscribeMessage((state) => {
      const first = !this._state;
      this._state = state;
      if (first) this._recover();
      this._renderList();
      if (this._sel) this._onRunsChanged();
    }, { type: "shell_ui/subscribe" });
    this._unsub.catch((err) => this._error(err));
    this._clock = setInterval(() => this._renderList(), 30000);
    if (this._runId) this._loadRun(this._runId);
  }

  _build() {
    this._menu = h("ha-menu-button");
    this._menu.hass = this._hass;
    this._menu.narrow = this._narrow;
    this._back = h("button", { class: "ib backbtn", title: this.t("back"), "aria-label": this.t("back"), hidden: true,
      onclick: () => this._leave(() => this._close()) }, icon("mdi:arrow-left"));
    this._title = h("h1", {}, "Shell UI");
    this._listEl = h("div", { class: "rows" });
    this._pickEl = h("div", { class: "pick", hidden: true });
    this._detailEl = h("main", { class: "pane detail" });
    this._msg = h("div", { role: "status" });
    this._app = h("div", { class: "app", "data-view": "list" },
      h("header", {}, this._back, this._menu, this._title,
        h("button", { class: "ib", title: this.t("new"), "aria-label": this.t("new"), onclick: () => this._leave(() => this._open("")) }, icon("mdi:plus")),
        h("button", { class: "ib", title: this.t("more"), "aria-label": this.t("more"), onclick: () => this._more() }, icon("mdi:dots-vertical"))),
      this._msg,
      h("div", { class: "body" },
        h("nav", { class: "pane list" },
          h("div", { class: "tools" }, h("input", { type: "search", placeholder: this.t("search"), "aria-label": this.t("search"),
            oninput: (e) => { this._query = e.target.value.toLowerCase(); this._renderList(); } })),
          this._listEl, this._pickEl),
        this._detailEl));
    this.shadowRoot.append(h("style", {}, CSS), this._app);
    this._renderDetail();
  }

  /* ------------------------------------------------------------ helpers */

  _ws(type, data = {}) {
    return this._hass.callWS({ type: `shell_ui/${type}`, ...data });
  }
  _notify(text, good) {
    clearTimeout(this._msgTimer);
    this._msg.className = `msg ${good ? "good" : ""}`;
    this._msg.replaceChildren(h("span", {}, text));
    this._msgTimer = setTimeout(() => this._clearMsg(), good ? 2500 : 8000);
  }
  _clearMsg() {
    this._msg.className = "";
    this._msg.replaceChildren();
  }
  _error(err) {
    const known = {
      pt: { name_required: "Informe um nome.", content_required: "O script está vazio.", invalid_timeout: "O tempo limite deve ficar entre 0 e 86400 segundos.",
        content_invalid: "O script passa de 100 KB ou tem caracteres inválidos.", invalid_id: "O nome precisa ter letras ou números.",
        id_exists: "Já existe um script com este identificador, ativo ou arquivado", invalid_field: "Use só letras minúsculas, números e _ no parâmetro",
        duplicate_field: "Nome de parâmetro ou segredo repetido", secret_required: "Escolha o segredo.", invalid_variable: "Use só letras, números e _ na variável do segredo", secrets_invalid: "Não foi possível ler os segredos", already_running: "Este script já está em execução.", missing_field: "Preencha o parâmetro obrigatório",
        bad_quotes: "Aspas desbalanceadas no comando", run_not_found: "Essa execução não está mais no histórico.", not_loaded: "A integração não está carregada.",
        not_found: "Este script não existe mais.", invalid_file: "O arquivo não é uma exportação válida da Shell UI.", ssh_missing: "O cliente SSH não está instalado.", ssh_key_exists: "Esta chave já existe.", ssh_invalid_host: "Host ou porta inválidos.", ssh_invalid_user: "Usuário inválido.", ssh_no_key: "Escolha uma chave.",
        ssh_unreachable: "Sem resposta SSH", ssh_changed: "A chave deste host mudou", ssh_failed: "O SSH falhou", not_archived: "Arquive o script antes de excluir.", still_running: "Este script ainda está em execução. Interrompa antes de excluir." },
      en: { name_required: "Enter a name.", content_required: "The script is empty.", invalid_timeout: "The timeout must be between 0 and 86400 seconds.",
        content_invalid: "The script is over 100 KB or has invalid characters.", invalid_id: "The name needs letters or numbers.",
        id_exists: "A script with this identifier already exists, active or archived", invalid_field: "Use only lowercase letters, numbers and _ in the parameter",
        duplicate_field: "Repeated parameter or secret name", secret_required: "Choose the secret.", invalid_variable: "Use only letters, numbers and _ in the variable of the secret", secrets_invalid: "The secrets cannot be read", already_running: "This script is already running.", missing_field: "Fill in the required parameter",
        bad_quotes: "Unbalanced quotes in the command", run_not_found: "That run is no longer in the history.", not_loaded: "The integration is not loaded.",
        not_found: "This script no longer exists.", invalid_file: "The file is not a valid Shell UI export.", ssh_missing: "The SSH client is not installed.", ssh_key_exists: "This key already exists.", ssh_invalid_host: "Invalid host or port.", ssh_invalid_user: "Invalid user.", ssh_no_key: "Choose a key.",
        ssh_unreachable: "No SSH answer", ssh_changed: "The key of this host has changed", ssh_failed: "SSH failed", not_archived: "Archive the script before deleting it.", still_running: "This script is still running. Stop it before deleting." },
    }[(this._hass.language || "").startsWith("pt") ? "pt" : "en"][err?.code];
    const detail = err?.message || "";
    if (!known) this._notify(`${this.t("failed")}: ${detail || err}`);
    else this._notify(known.endsWith(".") || !detail ? known : `${known}: ${detail}`);
  }
  _ago(iso) {
    const s = (Date.parse(iso) - Date.now()) / 1000;
    const f = new Intl.RelativeTimeFormat(this._hass.language || "en", { numeric: "auto" });
    for (const [unit, size] of [["day", 86400], ["hour", 3600], ["minute", 60]])
      if (Math.abs(s) >= size) return f.format(Math.round(s / size), unit);
    return f.format(Math.min(0, Math.round(s)), "second");
  }
  _date(iso) {
    return new Date(iso).toLocaleString(this._hass.language, { dateStyle: "short", timeStyle: "medium" });
  }
  _status(status) {
    return this.t(status === "timeout" ? "timeoutS" : status);
  }
  _dialog(build) {
    return new Promise((resolve) => {
      const dialog = h("dialog", { onclose: () => { dialog.remove(); resolve(dialog.result); } });
      const done = (value) => { dialog.result = value; dialog.close(); };
      dialog.append(...build(done));
      this.shadowRoot.append(dialog);
      dialog.showModal();
    });
  }
  _ask(text, yes, bad) {
    return this._dialog((done) => [h("p", {}, text), h("div", { class: "acts" },
      h("button", { class: "btn", onclick: () => done(false) }, this.t("cancel")),
      h("button", { class: `btn ${bad ? "bad" : "main"}`, onclick: () => done(true) }, yes))]);
  }
  async _copy(text) {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      // Browsers do not expose the API above without HTTPS
      const area = h("textarea", { value: text, style: "position:fixed;opacity:0" });
      this.shadowRoot.append(area);
      area.select();
      document.execCommand("copy");
      area.remove();
    }
    this._notify(this.t("copied"), true);
  }

  /* ----------------------------------------------------------------- list */

  _renderList() {
    if (!this._state) return;
    const { scripts, runs } = this._state;
    const match = scripts
      .filter((s) => `${s.name} ${s.id} ${s.description}`.toLowerCase().includes(this._query))
      .sort((a, b) => a.name.localeCompare(b.name));
    const row = (s) => {
      if (this._picked) return h("label", { class: "row pickrow" },
        h("input", { type: "checkbox", checked: this._picked.has(s.id), onchange: (e) => {
          this._picked[e.target.checked ? "add" : "delete"](s.id); this._renderPick(); } }), h("b", {}, s.name));
      const active = runs.find((r) => r.script_id === s.id && r.status === "running");
      const last = active || s.last_run;
      return h("div", { class: `row ${s.id === this._sel ? "on" : ""}` },
        h("button", { class: "open", onclick: () => s.id !== this._sel && this._leave(() => this._open(s.id)) },
          icon(s.icon),
          h("span", {}, h("b", {}, s.name),
            h("span", { class: `st ${last?.status || ""}` }, last ? `${this._status(last.status)}, ${this._ago(last.started_at)}` : this.t("never")))),
        !s.archived && (active
          ? h("button", { class: "ib", title: this.t("stop"), "aria-label": `${this.t("stop")}: ${s.name}`, onclick: () => this._stop(active.id) }, icon("mdi:stop"))
          : h("button", { class: "ib", title: this.t("run"), "aria-label": `${this.t("run")}: ${s.name}`, onclick: () => this._quickRun(s) }, icon("mdi:play"))));
    };
    const live = match.filter((s) => !s.archived);
    const old = match.filter((s) => s.archived);
    if (!scripts.length) {
      this._listEl.replaceChildren(h("div", { class: "blank" }, h("b", {}, this.t("empty")), h("p", {}, this.t("emptyHint")),
        h("button", { class: "btn main", onclick: () => this._open("") }, this.t("new")),
        h("button", { class: "btn", onclick: () => this._import() }, this.t("import"))));
      return;
    }
    this._listEl.replaceChildren(...live.map(row),
      ...(old.length ? [h("div", { class: "group" }, this.t("archivedList")), ...old.map(row)] : []),
      ...(match.length ? [] : [h("div", { class: "blank" }, this.t("noMatch"))]));
  }

  async _more() {
    const item = (done, key, name) => h("button", { class: "item", onclick: () => done(key) }, icon(name), this.t(key));
    const choice = await this._dialog((done) => [
      this._state?.scripts.length > 0 && item(done, "select", "mdi:checkbox-multiple-marked-outline"),
      item(done, "ssh", "mdi:key-chain"),
      item(done, "import", "mdi:import"),
      // The file picker only opens during the tap itself
      h("button", { class: "item", onclick: () => { this._chooseFile(); done(); } }, icon("mdi:file-upload-outline"), this.t("importFile")),
      h("div", { class: "acts" }, h("button", { class: "btn", onclick: () => done() }, this.t("cancel")))].filter(Boolean));
    if (choice === "import") this._import();
    if (choice === "ssh") this._leave(() => this._openSsh());
    if (choice === "select") this._leave(() => { this._close(); this._pick(new Set()); });
  }

  /* ----------------------------------------------------- selecting several */

  _pick(ids) {
    this._picked = ids;
    this._renderPick();
    this._renderList();
  }
  _renderPick() {
    this._pickEl.hidden = !this._picked;
    if (!this._picked) return;
    const n = this._picked.size;
    this._pickEl.replaceChildren(
      h("button", { class: "ib", title: this.t("cancel"), "aria-label": this.t("cancel"), onclick: () => this._pick(null) }, icon("mdi:close")),
      h("span", {}, `${n} ${this.t("selected")}`),
      h("button", { class: "ib", title: this.t("selectAll"), "aria-label": this.t("selectAll"),
        onclick: () => this._pick(new Set(this._state.scripts.map((s) => s.id))) }, icon("mdi:select-all")),
      h("button", { class: "ib", disabled: !n, title: this.t("export"), "aria-label": this.t("export"), onclick: () => this._export() }, icon("mdi:file-download-outline")),
      h("button", { class: "btn main", disabled: !n, onclick: () => this._bulk() }, this.t("edit")));
  }
  async _export() {
    let text;
    try {
      text = `${JSON.stringify(await this._ws("export", { ids: [...this._picked] }), null, 2)}\n`;
    } catch (err) {
      return this._error(err);
    }
    const url = URL.createObjectURL(new Blob([text], { type: "application/json" }));
    await this._dialog((done) => [h("h2", {}, `${this.t("export")} (${this._picked.size})`), h("p", { class: "hint" }, this.t("exportHint")),
      h("div", { class: "acts" }, h("button", { class: "btn", onclick: () => done() }, this.t("cancel")),
        h("button", { class: "btn", onclick: () => { done(); this._copy(text); } }, this.t("copy")),
        h("a", { class: "btn main", href: url, download: "shell_ui_scripts.json", onclick: () => setTimeout(() => done(), 0) }, this.t("download")))]);
    setTimeout(() => URL.revokeObjectURL(url), 60000);
  }
  _chooseFile() {
    const input = h("input", { type: "file", accept: ".json,application/json", hidden: true, onchange: () => {
      if (input.files[0]) this._importFile(input.files[0]);
      input.remove();
    } });
    this.shadowRoot.append(input);
    input.click();
  }
  async _importFile(file) {
    let scripts;
    try {
      const data = JSON.parse(await file.text());
      if (data.format !== "shell_ui" || data.version !== 1) throw new Error();
      scripts = data.scripts;
      if (!scripts.length || !scripts.every((s) => typeof s.id === "string")) throw new Error();
    } catch {
      return this._error({ code: "invalid_file" });
    }
    const exists = (s) => this._state.scripts.some((x) => x.id === s.id);
    // Replacing is a choice: only new scripts start selected
    const chosen = new Set(scripts.filter((s) => !exists(s)));
    const go = await this._dialog((done) => [h("h2", {}, this.t("importFile")), h("p", { class: "hint" }, this.t("fileHint")),
      ...scripts.map((s) => h("label", { class: "c" }, h("input", { type: "checkbox", checked: chosen.has(s),
        onchange: (e) => chosen[e.target.checked ? "add" : "delete"](s) }),
        h("span", { class: "cand" }, s.id, exists(s) && h("small", {}, this.t("fileReplace"))))),
      h("div", { class: "acts" }, h("button", { class: "btn", onclick: () => done(false) }, this.t("cancel")),
        h("button", { class: "btn main", onclick: () => done(true) }, this.t("importGo")))]);
    if (!go || !chosen.size) return;
    this._leave(async () => {
      this._close();
      try {
        await this._ws("import_file", { scripts: [...chosen] });
        this._notify(this.t("saved"), true);
      } catch (err) {
        this._error(err);
      }
    });
  }
  async _bulk() {
    const ids = [...this._picked];
    const changes = {};
    const choice = (key) => h("label", { class: "f" }, this.t(key), h("select", { onchange: (e) => {
      if (e.target.value) changes[key] = e.target.value === "yes"; else delete changes[key];
    } }, h("option", { value: "" }, this.t("keep")), h("option", { value: "yes" }, this.t("yes")), h("option", { value: "no" }, this.t("no"))));
    const go = await this._dialog((done) => [h("h2", {}, ids.length === 1 ? this.t("bulkOne") : this.t("bulkTitle").replace("{n}", ids.length)),
      h("div", { class: "inner" },
        h("label", { class: "f" }, this.t("timeout"), h("input", { type: "number", min: "0", max: "86400", placeholder: this.t("bulkTimeout"), oninput: (e) => {
          if (e.target.value === "") delete changes.timeout; else changes.timeout = Number(e.target.value);
        } })), choice("parallel"), choice("confirm"), choice("notify"), choice("keep_output")),
      h("div", { class: "acts" }, h("button", { class: "btn", onclick: () => done(false) }, this.t("cancel")),
        h("button", { class: "btn main", onclick: () => done(true) }, this.t("apply")))]);
    if (!go || !Object.keys(changes).length) return;
    try {
      await this._ws("bulk", { ids, changes });
      this._pick(null);
      this._notify(this.t("saved"), true);
    } catch (err) {
      this._error(err);
    }
  }

  /* --------------------------------------------------------------- detail */

  get _dirty() {
    return this._draft && JSON.stringify(this._draft) !== this._clean;
  }
  /** Keep the draft in the tab: the mobile app may reload the page. */
  _keepDraft() {
    try {
      if (this._dirty) sessionStorage.setItem("shell-ui-draft", JSON.stringify({ id: this._sel, draft: this._draft }));
      else sessionStorage.removeItem("shell-ui-draft");
    } catch { /* storage is blocked: carry on without a draft */ }
  }
  async _recover() {
    let kept;
    try {
      kept = JSON.parse(sessionStorage.getItem("shell-ui-draft"));
    } catch { /* nothing to recover */ }
    if (!kept || (kept.id && !this._state.scripts.some((s) => s.id === kept.id))) return;
    await this._open(kept.id);
    if (this._sel !== kept.id) return;
    this._draft = kept.draft;
    this._renderDetail();
    this._notify(this.t("recovered"), true);
  }
  async _leave(next) {
    if (this._dirty && !(await this._ask(this.t("discard"), this.t("discardYes"), true))) return;
    next();
  }
  _close() {
    this._page = null;
    this._sel = this._draft = this._script = null;
    this._runId = this._detail = null;
    clearTimeout(this._poll);
    this._keepDraft();
    this._renderDetail();
    this._renderList();
  }
  _setScript(script) {
    this._script = script;
    const src = script || { name: "", description: "", icon: "mdi:console", interpreter: this._state?.interpreters.includes("bash") === false ? "sh" : "bash",
      content: "", timeout: 60, fields: [], secrets: [], parallel: false, confirm: false, notify: false, keep_output: false, sensor: false, unit: "" };
    const { name, description, icon: ic, interpreter, content, timeout, parallel, confirm, notify, keep_output, sensor, unit } = src;
    this._draft = { name, description, icon: ic, interpreter, content, timeout, parallel, confirm, notify, keep_output, sensor, unit, fields: src.fields.map((f) => ({ ...f })),
      secrets: src.secrets.map((s) => ({ ...s })) };
    this._clean = JSON.stringify(this._draft);
  }
  async _open(id, tab = "script") {
    let script = null;
    try {
      if (id) script = await this._ws("get", { script_id: id });
    } catch (err) {
      return this._error(err);
    }
    if (this._picked) this._pick(null);
    this._page = null;
    this._sel = id;
    this._tab = tab;
    this._runId = this._detail = null;
    this._values = {};
    this._setScript(script);
    if (tab === "runs") this._pickLatest();
    this._renderDetail();
    this._renderList();
  }

  _renderDetail() {
    if (this._page) return this._renderSsh();
    const open = this._sel !== null;
    this._app.dataset.view = open ? "detail" : "list";
    this._back.hidden = !open;
    this._title.textContent = open ? this._script?.name || this.t("new") : "Shell UI";
    if (!open) {
      this._detailEl.replaceChildren(h("div", { class: "blank" }, h("p", {}, this.t("pick"))));
      return;
    }
    const tab = (key, label) => h("button", { role: "tab", "aria-selected": String(this._tab === key), onclick: () => this._setTab(key) }, label);
    this._bar = h("div", { class: "bar" });
    this._scroll = h("div", { class: "scroll" });
    this._detailEl.replaceChildren(
      ...(this._script ? [h("div", { class: "tabs", role: "tablist" }, tab("script", this.t("tabScript")), tab("runs", this.t("tabRuns")))] : []),
      this._scroll, this._bar);
    if (this._tab === "script") this._renderEditor();
    else this._renderRuns();
    this._renderBar();
  }
  _setTab(tab) {
    this._tab = tab;
    if (tab === "runs" && !this._runId) this._pickLatest();
    this._renderDetail();
  }

  _renderBar() {
    if (!this._bar) return;
    this._keepDraft();
    const archived = this._script?.archived;
    const active = this._activeRun();
    this._bar.replaceChildren(...[
      this._tab === "script" && h("button", { class: "btn", disabled: !this._dirty, onclick: () => this._save() }, this.t("save")),
      active
        ? h("button", { class: "btn bad", onclick: () => this._stop(active.id) }, icon("mdi:stop"), this.t("stop"))
        : !archived && h("button", { class: "btn main", onclick: () => this._run() }, icon("mdi:play"), this._dirty ? this.t("saveRun") : this.t("run")),
    ].filter(Boolean));
  }

  _renderEditor() {
    const d = this._draft;
    const set = (key, conv = (e) => e.target.value) => (e) => { d[key] = conv(e); this._renderBar(); };
    const hint = h("p", { class: "hint" });
    const setHint = () => { hint.textContent = this.t({ command: "hintCommand", python3: "hintPython" }[d.interpreter] || "hintScript"); };
    setHint();
    const raw = { spellcheck: false, autocapitalize: "off", autocomplete: "off", autocorrect: "off" };
    const nums = h("pre", { class: "nums", "aria-hidden": "true" });
    const colors = h("pre", { "aria-hidden": "true" });
    const paint = () => {
      nums.textContent = d.content.split("\n").map((_, i) => i + 1).join("\n");
      // The space keeps the height of an empty last line
      colors.replaceChildren(...tokenize(d.content, d.interpreter).map(([text, kind]) => (kind ? h("span", { class: kind }, text) : text)), " ");
    };
    const area = h("textarea", { ...raw, value: d.content, oninput: (e) => { set("content")(e); paint(); }, wrap: "off" });
    area.addEventListener("paste", (e) => {
      // Chromium takes many seconds to insert thousands of lines by itself
      const text = e.clipboardData?.getData("text/plain") || "";
      if (text.length < 20000) return;
      e.preventDefault();
      area.setRangeText(text, area.selectionStart, area.selectionEnd, "end");
      area.dispatchEvent(new Event("input", { bubbles: true }));
    });
    // The layer below has the colors and sets the size. The text on top is transparent
    const editor = h("div", { class: "editor" }, nums, h("div", { class: "layer" }, colors, area));
    this._area = area;
    paint();
    const has = this._state?.interpreters || [];
    const fields = h("div", { style: "display:flex;flex-direction:column;gap:8px" });
    const drawFields = () => fields.replaceChildren(...d.fields.map((f, i) => {
      const up = (key, get = (e) => e.target.value) => (e) => { f[key] = get(e); this._renderBar(); };
      return h("div", { class: "field" },
        h("input", { type: "text", ...raw, value: f.name, placeholder: this.t("fieldName"), "aria-label": this.t("fieldName"), oninput: up("name") }),
        h("input", { type: "text", ...raw, value: f.default, placeholder: this.t("fieldDefault"), "aria-label": this.t("fieldDefault"), oninput: up("default") }),
        h("label", { class: "c" }, h("input", { type: "checkbox", checked: f.required, onchange: up("required", (e) => e.target.checked) }), this.t("required")),
        h("button", { class: "ib", title: this.t("removeField"), "aria-label": this.t("removeField"),
          onclick: () => { d.fields.splice(i, 1); drawFields(); this._renderBar(); } }, icon("mdi:close")));
    }));
    drawFields();
    d.secrets ||= []; // drafts kept by an older version do not have it
    const secrets = h("div", { style: "display:flex;flex-direction:column;gap:8px" });
    const drawSecrets = () => secrets.replaceChildren(...d.secrets.map((s, i) => {
      const names = this._secretNames || [];
      const name = h("input", { type: "text", ...raw, value: s.name, placeholder: this.t("variable"), "aria-label": this.t("variable"),
        oninput: (e) => { s.name = e.target.value; this._renderBar(); } });
      const auto = (key) => key.replace(/[^A-Za-z0-9_]/g, "_").replace(/^(?=\d)/, "_");
      return h("div", { class: "field secret" },
        h("select", { "aria-label": this.t("secret"), onchange: (e) => {
          // The variable follows the secret until it is edited by hand
          if (!s.name || s.name === auto(s.secret)) name.value = s.name = auto(e.target.value);
          s.secret = e.target.value;
          drawSecrets();
          this._renderBar();
        } }, !s.secret && h("option", { value: "" }, this.t("secretPick")),
          s.secret && this._secretNames && !names.includes(s.secret) && h("option", { value: s.secret, selected: true }, s.secret),
          s.secret && !this._secretNames && h("option", { value: s.secret, selected: true }, s.secret),
          names.map((n) => h("option", { value: n, selected: n === s.secret }, n))),
        name,
        h("button", { class: "ib", title: this.t("removeSecret"), "aria-label": this.t("removeSecret"),
          onclick: () => { d.secrets.splice(i, 1); drawSecrets(); this._renderBar(); } }, icon("mdi:close")),
        s.secret && this._secretNames && !names.includes(s.secret) && h("p", { class: "hint bad" }, `${s.secret}: ${this.t("secretGone")}`));
    }));
    const addSecret = async () => {
      if (!(await this._loadSecrets(true))) return;
      if (!this._secretNames.length) return this._notify(this.t("noSecrets"));
      d.secrets.push({ name: "", secret: "" });
      drawSecrets();
      this._renderBar();
    };
    drawSecrets();
    if (d.secrets.length) this._loadSecrets().then((ok) => ok && secrets.isConnected && drawSecrets());
    const unit = h("label", { class: "f", hidden: !d.sensor }, this.t("unit"), h("input", { type: "text", ...raw, maxLength: 20, value: d.unit || "", oninput: set("unit") }));
    const usage = this._script && [["usageAction", `shell_ui.${this._script.id}`], ["usageButton", this._entity()], ...(this._script.sensor ? [["usageSensor", `sensor.shell_ui_${this._script.id}`]] : [])];
    const versions = [...(this._script?.versions || [])].reverse();
    const check = (key) => h("label", { class: "c" }, h("input", { type: "checkbox", checked: d[key], onchange: (e) => {
      set(key, () => e.target.checked)(e);
      if (key === "sensor") unit.hidden = !d.sensor;
    } }), this.t(key));

    this._scroll.replaceChildren(h("div", { class: "inner" },
      this._script?.archived && h("p", { class: "hint" }, this.t("archivedNote")),
      h("div", { class: "two" },
        h("label", { class: "f" }, this.t("name"), h("input", { type: "text", value: d.name, oninput: set("name") })),
        h("label", { class: "f" }, this.t("interpreter"), h("select", { onchange: (e) => { set("interpreter")(e); setHint(); paint(); } },
          ["bash", "sh", "python3", "command"].map((i) => h("option", { value: i, selected: i === d.interpreter, disabled: !has.includes(i) },
            (i === "command" ? this.t("command") : i) + (has.includes(i) ? "" : ` (${this.t("missing")})`)))))),
      h("label", { class: "f" }, this.t("content"), editor, hint),
      h("label", { class: "f" }, this.t("description"), h("input", { type: "text", value: d.description, oninput: set("description") })),
      h("section", {}, h("h2", {}, this.t("fields")), fields,
        h("div", {}, h("button", { class: "btn", onclick: () => { d.fields.push({ name: "", description: "", default: "", required: false }); drawFields(); this._renderBar(); } },
          icon("mdi:plus"), this.t("addField")))),
      h("section", {}, h("h2", {}, this.t("secrets")), h("p", { class: "hint" }, this.t("secretsHint")), secrets,
        h("div", {}, h("button", { class: "btn", onclick: addSecret }, icon("mdi:plus"), this.t("addSecret")))),
      h("section", {}, h("h2", {}, this.t("options")),
        h("div", { class: "two" },
          h("label", { class: "f" }, this.t("timeout"), h("input", { type: "number", min: "0", max: "86400", value: String(d.timeout), oninput: set("timeout", (e) => (e.target.value === "" ? -1 : Number(e.target.value))) })),
          h("label", { class: "f" }, this.t("icon"), h("input", { type: "text", ...raw, value: d.icon, oninput: set("icon") }))),
        check("parallel"), check("confirm"), check("notify"), h("p", { class: "hint" }, this.t("notifyHint")),
        check("keep_output"), h("p", { class: "hint" }, this.t("keepHint")),
        check("sensor"), h("p", { class: "hint" }, this.t("sensorHint")), unit),
      usage && h("section", {}, h("h2", {}, this.t("usage")), ...usage.map(([key, value]) => h("div", { class: "code" }, h("small", {}, this.t(key)), h("code", {}, value),
        h("button", { class: "ib", title: this.t("copy"), "aria-label": `${this.t("copy")} ${value}`, onclick: () => this._copy(value) }, icon("mdi:content-copy"))))),
      versions.length > 0 && h("section", {}, h("h2", {}, this.t("versions")), ...versions.map((v) => h("details", {
        ontoggle: (e) => e.target.open && e.target.querySelector(".cmp").replaceChildren(...this._diff(v, d)) },
        h("summary", { style: "min-height:40px;padding:8px 0;cursor:pointer" }, this._date(v.saved_at)), h("div", { class: "cmp" }),
        h("button", { class: "btn", style: "margin-top:8px", onclick: () => {
          d.content = v.content; d.interpreter = v.interpreter; this._renderEditor(); this._renderBar();
          this._scroll.scrollTop = 0; this._notify(this.t("versionLoaded"), true);
        } }, this.t("loadVersion"))))),
      this._script && h("div", { class: "acts start" }, h("button", { class: "btn", onclick: () => this._leave(() => this._duplicate()) }, this.t("duplicate")),
        h("button", { class: "btn", onclick: () => this._archive(!this._script.archived) },
        this.t(this._script.archived ? "restore" : "archive")),
      this._script.archived && h("button", { class: "btn bad", onclick: () => this._delete() }, this.t("delete")))));
  }
  /** What changed between a previous version and the editor. */
  _diff(version, draft) {
    const hint = (text) => h("p", { class: "hint", style: "margin-bottom:8px" }, text);
    const was = version.interpreter !== draft.interpreter && hint(`${this.t("interpreterWas")} ${version.interpreter}`);
    const lines = diffLines(version.content, draft.content);
    if (lines.every(([kind]) => kind === "=")) return [hint(this.t("diffSame")), was].filter(Boolean);
    const row = ([kind, text]) => h("code", { class: { "-": "del", "+": "ins" }[kind] || "" }, `${{ "-": "−", "+": "+" }[kind] || " "} ${text}`);
    const near = lines.map(() => false);
    lines.forEach(([kind], i) => { if (kind !== "=") near.fill(true, Math.max(0, i - 2), i + 3); });
    const body = h("div");
    for (let i = 0; i < lines.length; ) {
      let end = i + 1;
      while (end < lines.length && near[end] === near[i]) end++;
      const rows = lines.slice(i, end);
      if (near[i] || rows.length < 3) body.append(...rows.map(row));
      else {
        const more = h("button", { onclick: () => more.replaceWith(...rows.map(row)) }, `⋯ ${this.t("diffSkip").replace("{n}", rows.length)}`);
        body.append(more);
      }
      i = end;
    }
    return [hint(this.t("diffHint")), was, h("div", { class: "diff", tabIndex: 0 }, body)].filter(Boolean);
  }
  /** Selects the line of a syntax error, when the message has it. */
  _goToLine(error) {
    const lines = this._area.value.split("\n");
    // An unfinished block is reported after the last line
    const line = Math.min(Number(/line (\d+)/.exec(error)?.[1]), lines.length);
    if (!line) return;
    const start = lines.slice(0, line - 1).join("\n").length + (line > 1 ? 1 : 0);
    this._scroll.scrollTop = 0;
    this._area.closest(".editor").scrollTop = Math.max(0, (line - 4) * 21);
    this._area.focus({ preventScroll: true });
    this._area.setSelectionRange(start, start + lines[line - 1].length);
  }
  /** Loads the names of the secrets. Values never reach the panel. */
  async _loadSecrets(report) {
    try {
      this._secretNames = await this._ws("secrets");
      return true;
    } catch (err) {
      if (report) this._error(err);
      return false;
    }
  }
  _entity() {
    const reg = Object.values(this._hass.entities || {}).find((e) => e.platform === "shell_ui" && this._hass.states[e.entity_id] && e.entity_id === `button.shell_ui_${this._script.id}`);
    return reg?.entity_id || `button.shell_ui_${this._script.id}`;
  }

  /** Offers to fix a syntax error first. Returns whether to go on saving. */
  async _syntaxOk() {
    const { interpreter, content } = this._draft;
    if (this._script && this._script.content === content && this._script.interpreter === interpreter) return true;
    const error = await this._ws("check", { interpreter, content });
    if (!error) return true;
    const go = await this._dialog((done) => [h("h2", {}, this.t("syntaxTitle")), h("pre", { class: "err wrap", tabIndex: 0 }, error),
      h("div", { class: "acts" }, h("button", { class: "btn", onclick: () => done(true) }, this.t("syntaxSave")),
        h("button", { class: "btn main", onclick: () => done(false) }, this.t("syntaxFix")))]);
    if (!go) this._goToLine(error);
    return go;
  }
  async _save() {
    try {
      if (!(await this._syntaxOk())) return false;
      const script = await this._ws("save", { data: this._draft, ...(this._sel ? { script_id: this._sel } : {}) });
      const top = this._scroll.scrollTop;
      this._sel = script.id;
      this._setScript(script);
      this._renderDetail();
      this._renderList();
      this._scroll.scrollTop = top;
      this._notify(this.t("saved"), true);
      return true;
    } catch (err) {
      this._error(err);
      return false;
    }
  }
  /** Opens a new, unsaved script filled in with a copy of this one. */
  async _duplicate() {
    const { name } = this._script;
    this._setScript(this._script); // the saved one, without discarded changes
    const copy = { ...this._draft, name: this.t("copyOf").replace("{name}", () => name) };
    await this._open("");
    this._draft = copy;
    this._renderDetail();
    this._notify(this.t("copyHint"), true);
    const input = this._scroll.querySelector("input[type=text]");
    input.focus();
    input.select();
  }
  async _delete() {
    const { id, name } = this._script;
    if (!(await this._ask(this.t("deleteAsk").replace("{name}", () => `"${name}"`), this.t("delete"), true))) return;
    try {
      await this._ws("delete", { script_id: id });
      if (this._sel === id) this._close();
      this._notify(this.t("deleted"), true);
    } catch (err) {
      this._error(err);
    }
  }
  async _archive(archived) {
    if (archived && !(await this._ask(this.t("archiveAsk"), this.t("archive"), true))) return;
    try {
      await this._ws("archive", { script_id: this._sel, archived });
      this._script.archived = archived;
      this._renderDetail();
    } catch (err) {
      this._error(err);
    }
  }

  /* -------------------------------------------------------------- running */

  _runsOf(id) {
    return (this._state?.runs || []).filter((r) => r.script_id === id);
  }
  _activeRun() {
    return this._sel ? this._runsOf(this._sel).find((r) => r.status === "running") : undefined;
  }
  _pickLatest() {
    const last = this._runsOf(this._sel)[0];
    if (last) this._loadRun(last.id);
  }
  async _quickRun(s) {
    this._leave(async () => {
      if (this._sel !== s.id || this._dirty) await this._open(s.id, "runs");
      else this._setTab("runs");
      if (!s.fields.length) this._run();
    });
  }
  async _run() {
    if (this._dirty && !(await this._save())) return;
    const fields = this._script.fields;
    // With parameters, the form on the Runs tab comes first
    if (fields.length && this._tab !== "runs") return this._setTab("runs");
    if (this._script.confirm && !(await this._ask(this.t("runAsk"), this.t("run")))) return;
    const data = {};
    for (const f of fields) data[f.name] = this._values[f.name] ?? f.default;
    try {
      const run = await this._ws("run", { script_id: this._sel, data });
      this._clearMsg();
      this._runId = run.id;
      this._detail = run;
      this._tab = "runs";
      this._renderDetail();
      this._loadRun(run.id);
    } catch (err) {
      this._error(err);
    }
  }
  async _stop(runId) {
    try {
      await this._ws("stop", { run_id: runId });
    } catch (err) {
      this._error(err);
    }
  }
  /** Fetch the output, repeating every second while the script runs. */
  async _loadRun(id) {
    clearTimeout(this._poll);
    this._runId = id;
    try {
      const detail = await this._ws("output", { run_id: id });
      if (this._runId !== id || !this.isConnected) return;
      this._detail = detail;
      if (this._tab === "runs") this._renderOutput();
      clearTimeout(this._poll);
      if (detail.status === "running") this._poll = setTimeout(() => this._loadRun(id), 1000);
    } catch (err) {
      this._error(err);
    }
  }
  _onRunsChanged() {
    this._renderBar();
    if (this._tab !== "runs") return;
    this._renderHistory();
    const now = this._runsOf(this._sel).find((r) => r.id === this._runId);
    if (now && now.status !== this._detail?.status) this._loadRun(this._runId);
  }

  _renderRuns() {
    this._outEl = h("section");
    this._histEl = h("section");
    const fields = this._script.fields;
    this._scroll.replaceChildren(h("div", { class: "inner" },
      fields.length > 0 && !this._script.archived && h("section", {}, h("h2", {}, this.t("fields")), ...fields.map((f) =>
        h("label", { class: "f" }, f.name + (f.required ? " *" : ""), h("input", { type: "text", spellcheck: false, autocapitalize: "off",
          value: this._values[f.name] ?? f.default, oninput: (e) => { this._values[f.name] = e.target.value; } }),
          f.description && h("p", { class: "hint" }, f.description)))),
      this._outEl, this._histEl));
    this._renderOutput();
    this._renderHistory();
  }
  _line(r) {
    const parts = [this._status(r.status)];
    if (r.returncode !== null && r.status !== "ok") parts.push(`${this.t("code")} ${r.returncode}`);
    if (r.duration !== null) parts.push(`${r.duration.toLocaleString(this._hass.language)} s`);
    return h("span", { class: `st ${r.status}` }, parts.join(", "));
  }
  _renderOutput() {
    const r = this._detail;
    if (!this._outEl) return;
    if (!r) return this._outEl.replaceChildren();
    const old = this._outEl.querySelector("pre");
    const follow = !old || old.scrollHeight - old.scrollTop - old.clientHeight < 40;
    const pos = old?.scrollTop;
    const text = r.stdout || r.stderr;
    this._outEl.replaceChildren(...[this._line(r),
      r.truncated && h("p", { class: "hint" }, this.t("truncated")),
      r.stdout && h("div", { class: "code" }, h("pre", { style: "flex:1;min-width:0", tabIndex: 0 }, r.stdout)),
      r.stderr && h("p", { class: "hint" }, this.t("stderr")),
      r.stderr && h("pre", { class: r.status === "ok" ? "" : "err", tabIndex: 0 }, r.stderr),
      !text && r.status !== "running" && h("p", { class: "hint" }, this.t(r.output_lost ? "outputLost" : "noOutput")),
      text && h("div", {}, h("button", { class: "btn", onclick: () => this._copy([r.stdout, r.stderr].filter(Boolean).join("\n")) }, icon("mdi:content-copy"), this.t("copy")))].filter(Boolean));
    const pre = this._outEl.querySelector("pre");
    if (pre) pre.scrollTop = follow ? pre.scrollHeight : pos;
  }
  _renderHistory() {
    if (!this._histEl) return;
    const runs = this._runsOf(this._sel);
    this._histEl.replaceChildren(...(runs.length ? [h("h2", {}, this.t("tabRuns")), h("div", {}, runs.map((r) =>
      h("button", { class: "run", onclick: () => { this._loadRun(r.id); this._scroll.scrollTop = 0; } }, this._line(r),
        h("span", { class: "st" }, `${this._date(r.started_at)}, ${this.t(r.source)}`))))]
      : [h("p", { class: "hint" }, this.t("noRuns"))]));
  }

  /* ------------------------------------------------------------------ ssh */

  async _openSsh() {
    this._close();
    if (this._picked) this._pick(null);
    this._page = "ssh";
    this._ssh = null;
    this._renderSsh();
    await this._loadSsh();
  }
  async _loadSsh() {
    try {
      this._ssh = await this._ws("ssh");
    } catch (err) {
      this._error(err);
    }
    if (this._page) this._renderSsh();
  }
  /** Runs a command, then shows the page again with fresh data. */
  async _sshDo(type, data) {
    try {
      await this._ws(type, data);
      this._notify(this.t("saved"), true);
    } catch (err) {
      this._error(err);
    }
    await this._loadSsh();
  }
  _renderSsh() {
    const info = this._ssh;
    this._app.dataset.view = "detail";
    this._back.hidden = false;
    this._title.textContent = "SSH";
    const hint = (text) => h("p", { class: "hint" }, text);
    const row = (name, note, warn, test) => h("div", { class: "host" },
      h("span", {}, h("b", {}, name), h("span", { class: "st" }, note), warn && h("span", { class: "st error" }, ` ${warn}`)),
      h("button", { class: "btn", "aria-label": `${this.t("sshTest")}: ${name}`, onclick: test }, this.t("sshTest")));
    const body = !info ? [] : !info.available ? [hint(this.t("sshMissing"))] : [
      hint(this.t("sshIntro").replace("{dir}", info.dir)),
      h("section", {}, h("h2", {}, this.t("sshKey")),
        ...info.keys.flatMap((k) => [h("b", {}, k.name),
          k.open && h("p", { class: "hint bad" }, this.t("sshOpenKey").replace("{path}", `${info.dir}/${k.name}`)),
          k.public ? h("div", { class: "code" }, h("code", {}, k.public),
            h("button", { class: "ib", title: this.t("copy"), "aria-label": `${this.t("copy")} ${k.name}`, onclick: () => this._copy(k.public) }, icon("mdi:content-copy")))
            : hint(this.t("sshNoPublic"))]),
        hint(this.t(info.keys.length ? "sshAuthorize" : "sshNoKey")),
        !info.keys.length && h("div", {}, h("button", { class: "btn main", onclick: () => this._sshDo("ssh_create_key") }, this.t("sshCreateKey")))),
      info.aliases.length > 0 && h("section", {}, h("h2", {}, this.t("sshAliases")), h("div", {}, info.aliases.map((a) =>
        row(a.name, `${a.user ? `${a.user}@` : ""}${a.hostname || a.name}${a.port ? `:${a.port}` : ""}`, "", () => this._sshTest({ host: a.name, alias: true }))))),
      h("section", {}, h("h2", {}, this.t("sshHosts")),
        info.temporary > 0 && h("div", { class: "note" }, h("p", {}, this.t("sshTemporary").replace("{n}", info.temporary)),
          h("button", { class: "btn", onclick: () => this._sshDo("ssh_keep") }, this.t("sshKeep"))),
        info.hosts.length ? h("div", {}, info.hosts.map((x) => row(x.host + (x.port === 22 ? "" : `:${x.port}`),
          [...new Set(x.keys.map((k) => k.type.replace(/^ssh-|^ecdsa-sha2-/, "")))].join(", "), !x.permanent && this.t("sshTemp"),
          () => this._sshTest({ host: x.host, port: x.port })))) : !info.hidden && hint(this.t("sshNoHosts")),
        info.hidden > 0 && hint(this.t("sshHidden").replace("{n}", info.hidden)))];
    this._bar = h("div", { class: "bar" }, info?.available && h("button", { class: "btn main", onclick: () => this._sshAdd() }, icon("mdi:plus"), this.t("sshAdd")));
    this._scroll = h("div", { class: "scroll" }, h("div", { class: "inner" }, body));
    this._detailEl.replaceChildren(this._scroll, this._bar);
  }

  async _sshAdd() {
    const raw = { spellcheck: false, autocapitalize: "off", autocomplete: "off" };
    const host = h("input", { type: "text", ...raw });
    const port = h("input", { type: "number", min: "1", max: "65535", value: "22" });
    const go = await this._dialog((done) => [h("h2", {}, this.t("sshAdd")),
      h("div", { class: "inner" }, h("label", { class: "f" }, this.t("sshHost"), host), h("label", { class: "f" }, this.t("sshPort"), port)),
      h("div", { class: "acts" }, h("button", { class: "btn", onclick: () => done(false) }, this.t("cancel")),
        h("button", { class: "btn main", onclick: () => done(true) }, this.t("next")))]);
    if (!go) return;
    const target = { host: host.value.trim(), port: Number(port.value) };
    let scan;
    try {
      this._notify(this.t("sshTesting"), true);
      scan = await this._ws("ssh_scan", target);
      this._clearMsg();
    } catch (err) {
      return this._error(err);
    }
    if (scan.status === "known") return this._notify(this.t("sshAlready"), true);
    const changed = scan.status === "changed";
    const trust = await this._dialog((done) => [h("h2", {}, changed ? this.t("sshChangedTitle") : target.host),
      changed && h("p", { class: "bad" }, this.t("sshChangedText")),
      h("p", { class: "hint" }, this.t("sshVerify")),
      h("pre", { class: "wrap" }, "for f in /etc/ssh/ssh_host_*.pub; do ssh-keygen -lf $f; done"),
      ...scan.keys.map((k) => h("p", { class: "finger" }, h("b", {}, k.type), h("code", {}, k.fingerprint))),
      h("div", { class: "acts" }, h("button", { class: "btn", onclick: () => done(false) }, this.t("cancel")),
        h("button", { class: `btn ${changed ? "bad" : "main"}`, onclick: () => done(true) }, this.t(changed ? "sshReplace" : "sshTrust")))].filter(Boolean));
    if (trust) this._sshDo("ssh_trust", { ...target, replace: changed, keys: scan.keys.map(({ type, key }) => ({ type, key })) });
  }

  async _sshTest(target) {
    const { keys } = this._ssh;
    if (!target.alias && !keys.length) return this._notify(this.t("sshNoKey"));
    const user = h("input", { type: "text", value: "root", spellcheck: false, autocapitalize: "off", autocomplete: "off" });
    const key = h("select", {}, keys.map((k) => h("option", { value: k.name }, k.name)));
    const out = h("div", { role: "status" });
    const content = await this._dialog((done) => {
      const test = h("button", { class: "btn main", onclick: async () => {
        test.disabled = true;
        out.replaceChildren(h("p", { class: "hint" }, this.t("sshTesting")));
        try {
          const r = await this._ws("ssh_test", target.alias ? target : { ...target, user: user.value.trim(), key: key.value });
          out.replaceChildren(...[h("p", { class: r.ok ? "good" : "bad" }, this.t(r.ok ? "sshOk" : `sshR_${r.reason}`)),
            r.ok ? h("pre", { class: "wrap" }, r.command) : r.detail && h("pre", { class: "wrap err" }, r.detail),
            r.ok && h("button", { class: "btn", style: "margin-top:12px", onclick: () => done(`${r.command} 'uptime'`) }, this.t("sshUse"))].filter(Boolean));
        } catch (err) {
          done();
          this._error(err);
        }
        test.disabled = false;
      } }, this.t("sshTest"));
      return [h("h2", {}, target.host),
        ...(target.alias ? [] : [h("div", { class: "inner" }, h("label", { class: "f" }, this.t("sshUser"), user), h("label", { class: "f" }, this.t("sshKey"), key))]),
        out, h("div", { class: "acts" }, h("button", { class: "btn", onclick: () => done() }, this.t("close")), test)];
    });
    if (!content) return;
    await this._open("");
    this._draft.name = target.host;
    this._draft.content = content;
    this._renderDetail();
  }

  /* --------------------------------------------------------------- import */

  async _import() {
    let list;
    try {
      list = await this._ws("import_list");
    } catch (err) {
      return this._error(err);
    }
    const chosen = new Set(list.filter((c) => !c.exists).map((c) => c.id));
    const go = await this._dialog((done) => [h("h2", {}, this.t("importTitle")),
      h("p", { class: "hint" }, this.t(list.length ? "importHint" : "importNone")),
      ...list.map((c) => h("label", { class: "c" }, h("input", { type: "checkbox", checked: !c.exists, disabled: c.exists,
        onchange: (e) => (e.target.checked ? chosen.add(c.id) : chosen.delete(c.id)) }),
        h("span", { class: "cand" }, c.id + (c.exists ? ` (${this.t("already")})` : ""), h("small", {}, c.command.slice(0, 140))))),
      h("div", { class: "acts" }, h("button", { class: "btn", onclick: () => done(false) }, this.t("cancel")),
        chosen.size > 0 && h("button", { class: "btn main", onclick: () => done(true) }, this.t("importGo")))]);
    if (!go || !chosen.size) return;
    try {
      await this._ws("import", { ids: [...chosen] });
    } catch (err) {
      this._error(err);
    }
  }
}

if (!customElements.get("shell-ui-panel")) customElements.define("shell-ui-panel", ShellUiPanel);
