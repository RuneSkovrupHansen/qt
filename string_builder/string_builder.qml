import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Window {
    width: 300
    height: 200
    visible: true
    title: "Hello World"
    color: "#2b2b2b"

    readonly property list<string> greetings: ["Hello", "Hi", "What's up", "Salutation"]
    readonly property list<string> names: ["Rune", "Troels", "Seier"]

    function greet() {
        var greeting = greetings[Math.floor(Math.random() * greetings.length)]
        var name = names[Math.floor(Math.random() * names.length)]
        text.text = greeting + ", " + name
    }

    ColumnLayout {
        anchors.fill:  parent

        Text {
            id: text
            text: "Hello World"
            Layout.alignment: Qt.AlignHCenter
            color: "#d5d4d4"
        }
        Button {
            text: "Click me"
            Layout.alignment: Qt.AlignHCenter
            onClicked:  greet()
        }
    }

    Shortcut {
        sequences: [StandardKey.Quit, "Escape"]
        onActivated: Qt.quit()
    }
}