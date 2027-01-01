# <img src="https://raw.githubusercontent.com/rascalhia/ha-shell-ui/main/custom_components/shell_ui/brand/icon.png" alt="" width="40"> Shell UI

Create, edit, run and maintain shell scripts from the Home Assistant UI, without touching `configuration.yaml`.

> **In testing (0.8.0).** It is checked every day on the official Home Assistant container, in the oldest supported version (2026.2), the stable one and the beta. Running, stopping, SSH, actions and updating several machines in sequence have also worked on a real installation, but long-term use has not been validated yet. Keep your `shell_command` entries in YAML until you have checked each script.

<img src="https://raw.githubusercontent.com/rascalhia/ha-shell-ui/main/docs/images/desktop.png" alt="Shell UI on a desktop: the list of scripts next to the editor" width="800">

| Scripts | Editor | Output |
| --- | --- | --- |
| <img src="https://raw.githubusercontent.com/rascalhia/ha-shell-ui/main/docs/images/list.png" alt="List of scripts with the result of the last run" width="240"> | <img src="https://raw.githubusercontent.com/rascalhia/ha-shell-ui/main/docs/images/editor.png" alt="Script editor on a phone" width="240"> | <img src="https://raw.githubusercontent.com/rascalhia/ha-shell-ui/main/docs/images/run.png" alt="Output of a run and the run history" width="240"> |

## Install

On Home Assistant 2026.11 or newer, go to **Settings > Marketplace > Add from link**, enter `https://github.com/rascalhia/ha-shell-ui`, download it and continue from step 2. On older versions, add the same link to HACS as a custom repository of type **Integration**. To install by hand:

1. Copy `custom_components/shell_ui` to `/config/custom_components/shell_ui`.
2. Restart Home Assistant.
3. Go to **Settings > Devices & services > Add integration** and choose **Shell UI**.

The panel appears in the sidebar, for administrators only. It is available in English and Portuguese and follows your Home Assistant language.

## Usage

- **Action:** each script becomes `shell_ui.<identifier>`, with `stdout`, `stderr` and `returncode` in the response.
- **Button:** each script becomes `button.shell_ui_<identifier>`, with the result of the last run in its attributes. The button uses the default values of the parameters.
- **Sensor (optional):** turn on **Create a sensor with the result** in a script to get `sensor.shell_ui_<identifier>`, for charts and triggers. See [Result as a sensor](#result-as-a-sensor).
- **Event:** when a run ends, `shell_ui_finished` is fired with `script_id`, `status` and `returncode`. The status is `ok`, `error`, `timeout` or `stopped`.

```yaml
actions:
  - action: shell_ui.disk_usage
    data:
      folder: /media
    response_variable: result
  - action: notify.notify
    data:
      message: "{{ result.stdout }}"
```

The editor shows line numbers and colors. **Previous versions**, at the end of it, shows what changed since each version and can load it back.

The identifier is created from the name and does not change if you rename the script.

## Parameters

In bash, sh and python3, parameters arrive as environment variables. Use `"$folder"`, with quotes. The value is never interpreted as a command, unless the script itself does so, with `eval` for example.

"Command with template" works like `shell_command` with a template: one line, no pipes, and only the arguments accept `{{ }}`.

## Secrets

Instead of writing a password in a script, keep it in `/config/secrets.yaml` and choose it under **Secrets** in the editor. It arrives as an environment variable:

```bash
curl -s -H "Authorization: Bearer $nas_token" https://nas.local/api/status
```

- The script, its versions and the exported file only have the name of the secret. The panel never receives the value.
- `secrets.yaml` is read on every run, so a new password applies without a restart. If the secret is missing, the script does not run.
- Values with 4 characters or more show as `***` in the panel, in notifications and in the response of the action. This avoids accidents, but does not stop a script that changes the value before printing it.
- You can choose the variable name, such as `RESTIC_PASSWORD` for a program that expects it.
- In "Command with template", the program receives the variable, but `{{ }}` does not.
- Over SSH, variables do not reach the other machine. Prefer to keep the secret there: a value inside the command can show up in its process list.

## Result as a sensor

The value of the sensor is the last line printed by the last run that worked, so finish the script with the value you want:

```bash
df -P /media | awk 'NR==2 {print $5+0}'
```

- Fill in the unit, such as `%`, if the result is a number. Home Assistant then draws a chart and keeps long-term statistics. With a unit, a result that is not a number shows as unknown.
- If a run fails, the sensor keeps the previous value, and the `last_status` attribute shows the failure.
- The `output` attribute has the last 4 KB of the output, for templates. It is not recorded, and is empty after a restart unless the script keeps its output.
- The sensor does not run the script. Use an automation for that, for example every 30 minutes.
- Every Home Assistant user can see the value.

## Import from YAML

The import button copies your existing `shell_command` entries and does not change the YAML. Then:

1. Test each script in the panel.
2. Replace `shell_command.x` with `shell_ui.x` in your automations.
3. Only then remove the entries from YAML.

`!secret` values used in a command are copied already resolved.

## Manage several scripts

To create a script similar to another one, open it and choose **Duplicate** at the end of the editor. Everything is copied except previous versions and run history, and nothing is saved until you choose **Save**.

Open the menu (three dots) and choose **Select several**:

- **Edit** changes the timeout, simultaneous runs, confirmation, failure notification or saved output of all selected scripts.
- **Export** saves the selected scripts to a JSON file, to keep in Git or take to another installation. Use **Import from file** in the same menu to bring it back. Importing over an existing script is optional, and its previous content stays in the versions.

| Select | Edit |
| --- | --- |
| <img src="https://raw.githubusercontent.com/rascalhia/ha-shell-ui/main/docs/images/select.png" alt="Three scripts selected, with buttons to export and edit" width="240"> | <img src="https://raw.githubusercontent.com/rascalhia/ha-shell-ui/main/docs/images/bulk.png" alt="Dialog that edits three scripts at once" width="240"> |

The file includes the content of the scripts, so do not publish it if they contain passwords. It does not include previous versions or run history.

## SSH connections

Open the menu (three dots) and choose **SSH connections** to prepare Home Assistant to run commands on other machines:

- **Create a key** and copy its public part to `~/.ssh/authorized_keys` on each server. An existing key is never replaced.
- **Add a host** after comparing its fingerprint with the one shown on the server itself. If the key of a known host changes, the panel warns you and only replaces it if you confirm. The old key stays in the file as a comment.
- **Test the connection** and see why it fails: unknown host, refused key, wrong port and so on. When it works, the panel shows the full command and can create a script with it.

Everything is kept in `/config/.ssh`, which survives Home Assistant updates. The default `~/.ssh` does not, and the panel offers to copy its known hosts. Commands need to point to `/config/.ssh`, as the one shown after a test does. Existing scripts are not changed.

The private key has no passphrase and is included in Home Assistant backups, so protect them. Hosts in `/config/.ssh/config` are listed too, and can be tested.

## Catching errors

- **When saving**, the panel checks the syntax of the script without running it. You can fix the error, and the editor goes to its line, or save anyway.
- **When running**, turn on **Notify in Home Assistant if it fails** to get a notification with the end of the output. It goes away once the script works again. Every Home Assistant user can see it, so avoid it in scripts that print passwords.

<img src="https://raw.githubusercontent.com/rascalhia/ha-shell-ui/main/docs/images/syntax.png" alt="Syntax error shown before saving" width="240">

## Good to know

- Scripts run inside Home Assistant, with its permissions, in the `/config` folder. For another machine, use `ssh` with the key in `/config/.ssh` (see [SSH connections](#ssh-connections)).
- The panel is for administrators only. The actions and buttons can be triggered by any Home Assistant user, as with `shell_command`.
- Archiving disables the action and the button, and can be undone.
- Only archived scripts can be deleted, from the panel and after a confirmation. This erases the script, its versions, its history and its button, and cannot be undone.
- The last 20 versions of each script are kept. Past that limit, the oldest one is dropped.
- The last 10 runs of each script are kept after a restart, with status, duration and return code. A run interrupted by the restart shows as stopped.
- The output is kept in memory only, up to 256 KB of `stdout` and of `stderr`. Turn on **Keep the output after a restart** in a script to also save the last 16 KB of each. Turning it off erases the saved ones.
- The history is stored in `/config/.storage/shell_ui_history`.
- A process left in the background should redirect its output: `command >/dev/null 2>&1 &`.
- Scripts are stored in `/config/.storage/shell_ui`, which is included in Home Assistant backups. Use [secrets](#secrets) instead of writing passwords in them.
- Removing the integration does not delete that file.
