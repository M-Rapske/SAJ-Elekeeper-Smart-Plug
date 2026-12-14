<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="images/dark_logo.png">
    <img src="images/logo.png" alt="SAJ Elekeeper Smart Plug" width="480">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/hacs/integration"><img src="https://img.shields.io/badge/HACS-Custom-41BDF5.svg" alt="HACS"></a>
  <a href="https://github.com/M-Rapske/SAJ-Elekeeper-Smart-Plug/releases"><img src="https://img.shields.io/github/v/release/M-Rapske/SAJ-Elekeeper-Smart-Plug" alt="Release"></a>
  <a href="https://github.com/M-Rapske/SAJ-Elekeeper-Smart-Plug/actions/workflows/validate.yml"><img src="https://github.com/M-Rapske/SAJ-Elekeeper-Smart-Plug/actions/workflows/validate.yml/badge.svg" alt="Validate"></a>
  <a href="LICENSE.md"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT"></a>
</p>

# SAJ Elekeeper Smart Plug

**English** · [Deutsch](#deutsch)

An unofficial Home Assistant custom integration for SAJ Elekeeper Smart Plugs.
It provides switch control and power/energy measurements through SAJ's private
Elekeeper cloud API.

> [!WARNING]
> This project uses an undocumented private API. SAJ can change or disable it at
> any time. This integration is not affiliated with, endorsed by, or supported
> by SAJ.

## Features

- One Home Assistant switch for each Elekeeper Smart Plug
- Current power, voltage, current, device status, and daily/monthly/lifetime
  energy sensors
- Login with a **username or email address**
- Portal selection for Europe, China, and other countries/regions
- Configurable whole-minute update interval from 1 to 1,440 minutes
- Corrected switch-state handling based on Elekeeper's `deviceSwitch` value
- Change username or password later via **Reconfigure**, without losing entities

The integration intentionally creates no entities for inverters, batteries,
wallboxes, or plant-level values.

## Installation

### HACS

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=M-Rapske&repository=SAJ-Elekeeper-Smart-Plug&category=integration)

1. Search for **SAJ Elekeeper Smart Plug** in HACS (or use the button above).
2. Download it and restart Home Assistant.

Until the integration is listed in the HACS default catalog, add it first via
**HACS → ⋮ → Custom repositories** with
`https://github.com/M-Rapske/SAJ-Elekeeper-Smart-Plug` as an **Integration**.

### Manual

1. Copy `custom_components/saj_elekeeper_smart_plug` into your Home Assistant
   configuration directory at
   `/config/custom_components/saj_elekeeper_smart_plug`.
2. Restart Home Assistant.

## Migration from version 0.x

Version 1.0 changes the integration domain from `saj_elekeeper` to
`saj_elekeeper_smart_plug`. Remove the old integration in Home Assistant, copy
the new folder, restart Home Assistant, and add **SAJ Elekeeper Smart Plug**
again. Home Assistant creates new entity IDs because the domain has changed.

## Configuration

[![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=saj_elekeeper_smart_plug)

1. Go to **Settings → Devices & services → Add integration**.
2. Select **SAJ Elekeeper Smart Plug**.
3. Select the portal region where your account was created.
4. Enter your username or email address and password.
5. Select the plant when your account has more than one.

To change the update interval later, open **Settings → Devices & services → SAJ
Elekeeper Smart Plug → Configure**. The API is polled because no usable Smart
Plug push endpoint is currently available.

To change username or password later, open the integration, choose
**⋮ → Reconfigure** and enter the new credentials.

Only a rejected login asks for the password again. Temporary server errors
during login are retried at the next interval, and every failed login is logged
as a warning with the error code.

## Portal regions

| Region | Portal |
| --- | --- |
| Europe | `https://eop.saj-electric.com` |
| China | `https://op.saj-electric.cn` |
| Other countries/regions | `https://iop.saj-electric.com` |

Existing configurations without a saved region continue to use the European
portal for backwards compatibility.

## Requirements

Home Assistant installs the required cryptography dependency automatically.
The integration uses Elekeeper's current V2 web-portal login directly, including
its password encryption and browser user agent. This avoids the removed V1
login path and the HTTP 404 response returned by Elekeeper to generic HTTP
client user agents.

Local brand images are included in
`custom_components/saj_elekeeper_smart_plug/brand/`.
They are displayed by Home Assistant 2026.3 and newer.

## Translations

The integration includes full UI translations for English, German, French,
Spanish, Italian, Dutch, Portuguese (Brazil and Portugal), Polish, Czech,
Russian, Ukrainian, Turkish, Simplified and Traditional Chinese, Japanese, and
Korean. Home Assistant falls back to English for other interface languages.

## Security and support

Credentials are stored only in Home Assistant's configuration storage. Never
share passwords, bearer tokens, or complete API responses in issues.

For bugs, please use the
[issue form](https://github.com/M-Rapske/SAJ-Elekeeper-Smart-Plug/issues/new/choose)
and add the log lines containing `saj_elekeeper_smart_plug`.

## License

This project is licensed under the [MIT License](LICENSE.md).

---

<a id="deutsch"></a>

# SAJ Elekeeper Smart Plug (Deutsch)

[English](#saj-elekeeper-smart-plug) · **Deutsch**

Inoffizielle Home-Assistant-Custom-Integration für SAJ-Elekeeper-Smart-Plugs.
Sie bietet Schalter sowie Leistungs- und Energiemessung über die private
Elekeeper-Cloud-API von SAJ.

> [!WARNING]
> Dieses Projekt nutzt eine undokumentierte, private API. SAJ kann sie jederzeit
> ändern oder abschalten. Die Integration ist nicht mit SAJ verbunden und wird
> von SAJ weder unterstützt noch empfohlen.

## Funktionen

- Ein Home-Assistant-Schalter pro Elekeeper-Smart-Plug
- Sensoren für aktuelle Leistung, Spannung, Strom, Gerätestatus sowie Tages-,
  Monats- und Gesamtenergie
- Anmeldung mit **Benutzername oder E-Mail-Adresse**
- Portalauswahl für Europa, China und andere Länder/Regionen
- Aktualisierungsintervall in ganzen Minuten von 1 bis 1.440
- Korrekte Schaltzustände auf Basis des Elekeeper-Werts `deviceSwitch`
- Benutzername oder Passwort später über **Neu konfigurieren** ändern, ohne
  Entitäten zu verlieren

Für Wechselrichter, Batterien, Wallboxen oder Anlagenwerte legt die Integration
bewusst keine Entitäten an. Dafür gibt es
[SAJ Elekeeper](https://github.com/M-Rapske/SAJ-Elekeeper).

## Installation

### HACS

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=M-Rapske&repository=SAJ-Elekeeper-Smart-Plug&category=integration)

1. In HACS nach **SAJ Elekeeper Smart Plug** suchen (oder den Button oben verwenden).
2. Herunterladen und Home Assistant neu starten.

Solange die Integration noch nicht in der HACS-Standardliste steht, zuerst über
**HACS → ⋮ → Benutzerdefinierte Repositories** die Adresse
`https://github.com/M-Rapske/SAJ-Elekeeper-Smart-Plug` als **Integration**
hinzufügen.

### Manuell

1. `custom_components/saj_elekeeper_smart_plug` in das Home-Assistant-
   Konfigurationsverzeichnis nach
   `/config/custom_components/saj_elekeeper_smart_plug` kopieren.
2. Home Assistant neu starten.

## Umstieg von Version 0.x

Version 1.0 ändert die Integrationsdomäne von `saj_elekeeper` zu
`saj_elekeeper_smart_plug`. Die alte Integration in Home Assistant entfernen,
den neuen Ordner kopieren, Home Assistant neu starten und
**SAJ Elekeeper Smart Plug** neu hinzufügen. Durch die neue Domäne entstehen
neue Entitäts-IDs.

## Einrichtung

[![Integration hinzufügen](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=saj_elekeeper_smart_plug)

1. **Einstellungen → Geräte & Dienste → Integration hinzufügen** öffnen.
2. **SAJ Elekeeper Smart Plug** auswählen.
3. Die Portalregion wählen, in der das Konto angelegt wurde.
4. Benutzername oder E-Mail-Adresse und Passwort eingeben.
5. Bei mehreren Anlagen die gewünschte Anlage auswählen.

Das Aktualisierungsintervall lässt sich später unter **Einstellungen → Geräte &
Dienste → SAJ Elekeeper Smart Plug → Konfigurieren** ändern. Die API wird
abgefragt, weil derzeit kein nutzbarer Push-Endpunkt für Smart Plugs existiert.

Benutzername oder Passwort lassen sich über die Integration unter
**⋮ → Neu konfigurieren** ändern.

Nur eine abgelehnte Anmeldung führt zur erneuten Passwortabfrage.
Vorübergehende Serverfehler bei der Anmeldung werden beim nächsten Intervall
wiederholt; jede fehlgeschlagene Anmeldung wird mit Fehlercode als Warnung
protokolliert.

## Portalregionen

| Region | Portal |
| --- | --- |
| Europa | `https://eop.saj-electric.com` |
| China | `https://op.saj-electric.cn` |
| Andere Länder/Regionen | `https://iop.saj-electric.com` |

Bestehende Einrichtungen ohne gespeicherte Region verwenden weiterhin das
europäische Portal.

## Voraussetzungen

Home Assistant installiert die benötigte Abhängigkeit `cryptography`
automatisch. Die Integration nutzt direkt die aktuelle V2-Anmeldung des
Elekeeper-Webportals inklusive Passwortverschlüsselung und Browserkennung.
Damit entfällt der abgeschaltete V1-Anmeldeweg und die HTTP-404-Antwort, die
Elekeeper an allgemeine HTTP-Clients sendet.

Eigene Logos liegen in `custom_components/saj_elekeeper_smart_plug/brand/` und
werden ab Home Assistant 2026.3 angezeigt.

## Übersetzungen

Die Oberfläche ist übersetzt in Englisch, Deutsch, Französisch, Spanisch,
Italienisch, Niederländisch, Portugiesisch (Brasilien und Portugal), Polnisch,
Tschechisch, Russisch, Ukrainisch, Türkisch, vereinfachtes und traditionelles
Chinesisch, Japanisch und Koreanisch. Für andere Sprachen nutzt Home Assistant
Englisch.

## Sicherheit und Unterstützung

Zugangsdaten werden nur im Konfigurationsspeicher von Home Assistant abgelegt.
Bitte niemals Passwörter, Bearer-Tokens oder vollständige API-Antworten in
Issues posten.

Fehler bitte über das
[Fehlerformular](https://github.com/M-Rapske/SAJ-Elekeeper-Smart-Plug/issues/new/choose)
melden und die Protokollzeilen mit `saj_elekeeper_smart_plug` beifügen.

## Lizenz

Dieses Projekt steht unter der [MIT-Lizenz](LICENSE.md).
