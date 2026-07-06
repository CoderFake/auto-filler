import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Material
import QtQuick.Layouts

ApplicationWindow {
    id: window
    visible: true
    width: 760
    height: 680
    minimumWidth: 520
    minimumHeight: 520
    title: "Auto-Filler"

    Material.theme: Qt.styleHints.colorScheme === Qt.ColorScheme.Dark ? Material.Dark : Material.Light
    Material.accent: Material.Teal

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 12

        RowLayout {
            Layout.fillWidth: true
            spacing: 16

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 4
                Label { text: "Email" }
                TextField {
                    id: emailField
                    Layout.fillWidth: true
                    text: bridge.savedEmail
                    placeholderText: "you@example.com"
                }
            }

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 4
                Label { text: "Password" }
                TextField {
                    id: passwordField
                    Layout.fillWidth: true
                    text: bridge.savedPassword
                    echoMode: TextInput.Password
                }
            }
        }

        ScrollableTextArea {
            id: userInfoArea
            Layout.fillWidth: true
            Layout.preferredHeight: window.height * 0.18
            text: bridge.savedUserInfoText
            placeholder: "Stephanie Santana\nhttps://www.instagram.com/glamzilla/\nhttps://www.tiktok.com/@glamzilla"
        }

        Label { text: "Registration URLs (one per line)" }
        ScrollableTextArea {
            id: urlsArea
            Layout.fillWidth: true
            Layout.preferredHeight: window.height * 0.14
            text: bridge.savedUrlsText
            placeholder: "https://af.uppromote.com/lanyspace/register"
        }

        RowLayout {
            Layout.fillWidth: true

            Item { Layout.fillWidth: true }

            BusyIndicator {
                running: bridge.running
                visible: bridge.running
                implicitWidth: 24
                implicitHeight: 24
            }

            Button {
                text: "Clear"
                enabled: !bridge.running
                flat: true
                onClicked: {
                    userInfoArea.text = ""
                    urlsArea.text = ""
                    bridge.clearLog()
                }
            }

            Button {
                text: bridge.running ? "Running..." : "Run"
                enabled: !bridge.running
                highlighted: true
                onClicked: bridge.requestRun(
                    emailField.text,
                    passwordField.text,
                    userInfoArea.text,
                    urlsArea.text
                )
            }
        }

        Label { text: "Log" }
        ScrollableTextArea {
            id: logArea
            Layout.fillWidth: true
            Layout.fillHeight: true
            readOnly: true
            text: bridge.logText
            fontFamily: "monospace"
        }
    }
}
