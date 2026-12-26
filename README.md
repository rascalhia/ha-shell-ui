# Shell UI

Crie, edite, execute e mantenha shell scripts pela interface do Home Assistant, sem mexer no `configuration.yaml`.

> **Em teste (0.1.0).** Os testes automatizados passam no Home Assistant 2026.2.3 e 2026.10.4, mas a integração ainda não foi validada em uso real no HAOS nem no app do celular. Mantenha seus `shell_command` no YAML até conferir cada script.

## Instalar

Pelo HACS, adicione `https://github.com/rascalhia/ha-shell-ui` como repositório personalizado do tipo **Integração**, instale e siga a partir do passo 2. Para instalar à mão:

1. Copie `custom_components/shell_ui` para `/config/custom_components/shell_ui`.
2. Reinicie o Home Assistant.
3. Em **Configurações > Dispositivos e serviços > Adicionar integração**, escolha **Shell UI**.

O painel aparece na barra lateral, só para administradores.

## Usar

- **Ação:** cada script vira `shell_ui.<identificador>`, com resposta `stdout`, `stderr` e `returncode`.
- **Botão:** cada script vira `button.shell_ui_<identificador>`, com o resultado da última execução nos atributos. O botão usa os valores padrão dos parâmetros.
- **Evento:** ao terminar, dispara `shell_ui_finished` com `script_id`, `status` e `returncode`. O status é `ok`, `error`, `timeout` ou `stopped`.

```yaml
actions:
  - action: shell_ui.uso_de_disco
    data:
      pasta: /media
    response_variable: resultado
  - action: notify.notify
    data:
      message: "{{ resultado.stdout }}"
```

O identificador é criado a partir do nome e não muda se você renomear o script.

## Parâmetros

Em bash, sh e python3, os parâmetros chegam como variáveis de ambiente. Use `"$pasta"`, com aspas. O valor nunca é interpretado como comando, a não ser que o próprio script faça isso, com `eval` por exemplo.

"Comando com template" funciona como o `shell_command` com template: uma linha, sem pipes, e só os argumentos aceitam `{{ }}`.

## Importar do YAML

O botão de importar copia os `shell_command` existentes e não altera o YAML. Depois:

1. Teste cada script no painel.
2. Troque `shell_command.x` por `shell_ui.x` nas automações.
3. Só então remova do YAML.

Valores de `!secret` usados no comando são copiados já resolvidos.

## Bom saber

- Os scripts rodam dentro do Home Assistant, com as permissões dele, na pasta `/config`. Para outra máquina, use `ssh` com a chave em `/config/.ssh`.
- O painel é só para administradores. As ações e os botões podem ser acionados por qualquer usuário do Home Assistant, como no `shell_command`.
- Nada é apagado pelo painel: arquivar desativa a ação e o botão, e dá para restaurar.
- São guardadas as últimas 20 versões de cada script. Quando esse limite passa, a mais antiga sai.
- A saída das últimas 10 execuções fica só na memória e some ao reiniciar. São mantidos até 256 KB de `stdout` e de `stderr`.
- Um processo deixado em segundo plano deve redirecionar a saída: `comando >/dev/null 2>&1 &`.
- Os scripts ficam em `/config/.storage/shell_ui`, incluídos no backup do Home Assistant. Evite escrever senhas neles.
- Remover a integração não apaga esse arquivo.
