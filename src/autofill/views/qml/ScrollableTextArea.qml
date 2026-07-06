import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Material
import QtQuick.Layouts

Frame {
    id: root

    property alias text: area.text
    property string fontFamily: ""
    property string placeholder: ""
    property bool readOnly: false

    padding: 0

    Flickable {
        id: flick
        anchors.fill: parent
        clip: true
        contentWidth: width
        contentHeight: area.implicitHeight
        boundsBehavior: Flickable.StopAtBounds

        ScrollBar.vertical: ScrollBar {
            policy: ScrollBar.AsNeeded
        }

        TextArea.flickable: TextArea {
            id: area
            wrapMode: TextArea.Wrap
            readOnly: root.readOnly
            selectByMouse: true
            placeholderText: root.placeholder
            font.family: root.fontFamily !== "" ? root.fontFamily : font.family
            background: null
        }
    }
}
