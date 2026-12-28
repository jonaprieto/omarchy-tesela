pragma ComponentBehavior: Bound
import QtQuick
import Quickshell
import Quickshell.Hyprland
import Quickshell.Io
import qs.Commons
import qs.Commons as Commons
import qs.Ui

BarWidget {
  id: root
  moduleName: "jonaprieto.tesela"
  implicitWidth: icon.implicitWidth
  implicitHeight: icon.implicitHeight
  property bool opened: false
  FileView {
    id: keyboardMode
    path: Quickshell.env("HOME") + "/.local/state/omarchy/macmode"
    printErrors: false
    watchChanges: true
    onFileChanged: reload()
  }
  readonly property bool mac: keyboardMode.text().trim() === "mac"
  readonly property string superKey: mac ? "⌘ Super" : "Super"
  readonly property string altKey: mac ? "⌥ Alt" : "Alt"
  property string currentMode: ""
  readonly property bool zen: saved.end > 0
  function focusAction(action) {
    if (moduleName !== "jonaprieto.tesela" || !bar) return
    if (["sync", "hover-on", "hover-off", "start", "stop", "0", "15", "30", "45"].includes(action))
      bar.run("python3 ~/.config/omarchy/plugins/jonaprieto.tesela/focus.py " + action)
  }
  function refreshFocus() {
    focusAction("sync")
  }
  onBarChanged: if (bar) Qt.callLater(refreshFocus)
  Connections {
    target: Hyprland
    function onRawEvent(event) {
      if (event && event.name === "configreloaded") root.refreshFocus()
    }
  }
  FileView {
    id: status
    path: Quickshell.env("XDG_RUNTIME_DIR") + "/jonaprieto.tesela.json"
    watchChanges: true
    printErrors: false
    onFileChanged: reload()
    JsonAdapter {
      id: saved
      property real end: 0
      property int level: 15
      property int completed: 0
      property bool hover: false
      property bool vimKeys: false
    }
  }
  function close() { opened = false }
  function dispatch(action) {
    close()
    bar.run("hyprctl dispatch '" + action + "'")
  }

  Translations { id: strings; directory: Qt.resolvedUrl("i18n") }
  Process {
    id: query
    command: ["omarchy-hyprland-workspace-layout-current"]
    stdout: StdioCollector {
      onStreamFinished: root.currentMode = text.trim()
    }
  }

  WidgetButton {
    id: icon
    anchors.fill: parent
    bar: root.bar
    text: root.zen ? "󰔛" : "󱂬"
    active: root.zen
    tooltipText: strings.t("title")
    onPressed: {
      root.opened = !root.opened
      if (root.opened) {
        root.currentMode = ""
        query.running = true
      }
    }
  }

  component Key: Button {
    bordered: true
    foreground: Commons.Color.popups.text
    horizontalPadding: Style.space(3)
  }
  component Label: Text {
    textFormat: Text.PlainText
    color: Commons.Color.popups.text
    font.family: Style.font.family
    font.pixelSize: Style.font.body
    anchors.verticalCenter: parent.verticalCenter
  }
  component Controls: Row {
    id: line
    required property string operation
    width: parent.width
    spacing: Style.space(5)
    Label {
      width: line.width * 0.32
      text: strings.t(line.operation)
    }
    Repeater {
      model: line.operation === "resize" ? ["↔ −","↔ +","↕ −","↕ +"] : ["←","↓","↑","→"]
      Key {
        required property int index
        required property string modelData
        width: (line.width * 0.68 - 4 * line.spacing) / 4
        text: modelData
        tooltipText: {
          if (line.operation === "focus") {
            const vim = root.superKey + " + Shift + " + "HJKL"[index]
            if (root.mac && (index === 0 || index === 3)) return saved.vimKeys ? vim : ""
            if (saved.vimKeys) return root.superKey + " + " + modelData + "  /  " + vim
          }
          const shift = line.operation === "swap" || (line.operation === "resize" && index >= 2)
          const key = line.operation === "resize" ? ["−", "=", "−", "="][index] : modelData
          return root.superKey + (shift ? " + Shift + " : " + ") + key
        }
        onClicked: {
          if (line.operation === "resize") {
            const x = [-100,100,0,0][index]
            const y = [0,0,-100,100][index]
            root.dispatch("hl.dsp.window.resize({ x = " + x + ", y = " + y + ", relative = true })")
          } else {
            const fn = line.operation === "focus" ? "focus" : "window.swap"
            root.dispatch('hl.dsp.' + fn + '({ direction = "' + "ldur"[index] + '" })')
          }
        }
      }
    }
  }

  PopupCard {
    id: popup
    anchorItem: root
    bar: root.bar
    owner: root
    open: root.opened
    contentWidth: popup.fittedContentWidth(Style.space(380))
    contentHeight: popup.fittedContentHeight(body.implicitHeight)
    Column {
      id: body
      width: parent.width
      spacing: Style.space(8)
      Key {
        width: parent.width
        text: strings.t("blank")
        tooltipText: strings.t("wake")
        onClicked: {
          root.close()
          root.bar.run("python3 ~/.config/omarchy/plugins/jonaprieto.tesela/blank.py")
        }
      }
      Text {
        textFormat: Text.PlainText
        text: strings.t("workspace")
        font.family: Style.font.family
        font.pixelSize: Style.font.subtitle
        font.bold: true
        color: Commons.Color.popups.text
      }
      Row {
        id: modes
        width: parent.width
        spacing: Style.space(5)
        Repeater {
          model: ["dwindle","floating","scrolling"]
          Key {
            required property string modelData
            width: (modes.width - 2 * modes.spacing) / 3
            tooltipText: strings.t("cycle") + " · " + root.superKey + " + L / " + root.superKey + " + " + root.altKey + " + L"
            selected: root.currentMode === modelData
            text: strings.t(modelData)
            onClicked: {
              root.close()
              root.bar.run("omarchy-hyprland-workspace-layout-toggle " + modelData)
            }
          }
        }
      }
      Controls { operation: "focus" }
      Toggle {
        width: parent.width
        foreground: Commons.Color.popups.text
        label: strings.t("hover")
        checked: saved.hover
        onClicked: root.focusAction(saved.hover ? "hover-off" : "hover-on")
      }
      Controls { operation: "swap" }
      Controls { operation: "resize" }
      Key {
        width: parent.width
        iconText: "󱂬"
        tooltipText: root.superKey + " + T"
        text: strings.t("toggle")
        onClicked: root.dispatch('hl.dsp.window.float({ action = "toggle" })')
      }
      Row {
        id: dimRow
        width: parent.width
        spacing: Style.space(5)
        Label {
          width: dimRow.width * 0.32
          text: strings.t("dim")
        }
        Repeater {
          model: [0, 15, 30, 45]
          Key {
            required property int modelData
            width: (dimRow.width * 0.68 - 4 * dimRow.spacing) / 4
            text: modelData ? Commons.I18n.formatNumber(modelData) + "%" : strings.t("off")
            selected: saved.level === modelData
            onClicked: root.focusAction(String(modelData))
          }
        }
      }
      Key {
        width: parent.width
        iconText: "󰔛"
        selected: root.zen
        text: strings.t(root.zen ? "end" : "zen")
        tooltipText: strings.t("hint") + "\n" + strings.t("quiet") + " · " + root.superKey + " + Ctrl + " + root.altKey + " + ,"
        onClicked: {
          root.close()
          root.focusAction(root.zen ? "stop" : "start")
        }
      }
      Text {
        width: parent.width
        textFormat: Text.PlainText
        horizontalAlignment: Text.AlignHCenter
        color: Commons.Color.popups.text
        font.family: Style.font.family
        font.pixelSize: Style.font.body
        text: strings.t("completed").arg(Commons.I18n.formatNumber(saved.completed))
      }
    }
  }
}
