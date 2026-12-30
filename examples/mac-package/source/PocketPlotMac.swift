// Minimal bilingual AppKit sample. Run without arguments to interact with the garden.
// --capture DIR saves only the app's own content view, never the desktop.
import AppKit

final class Garden: NSView {
    let zh: Bool
    var watered = Set([1])
    var buttons = [NSButton]()
    var count = NSTextField(labelWithString: "")

    init(zh: Bool) {
        self.zh = zh
        super.init(frame: NSRect(x: 0, y: 0, width: 860, height: 470))
        wantsLayer = true
        layer?.backgroundColor = NSColor.white.cgColor
        label(zh ? "口袋花圃" : "Pocket Plot", 46, 382, 34)
        label(zh ? "本次浇水" : "This session", 48, 338, 20)
        count = label("", 680, 390, 24)
        let plants = zh ? ["罗勒", "薄荷", "迷迭香"] : ["Basil", "Mint", "Rosemary"]
        for (i, plant) in plants.enumerated() {
            let y = 242 - 91 * i
            let line = NSBox(frame: NSRect(x: 48, y: y + 64, width: 764, height: 1))
            line.boxType = .separator
            addSubview(line)
            label(plant, 48, y, 26)
            let b = NSButton(title: "", target: self, action: #selector(toggle(_:)))
            b.frame = NSRect(x: 575, y: y - 8, width: 245, height: 52)
            b.controlSize = .large
            b.bezelStyle = .rounded
            b.tag = i
            buttons.append(b)
            addSubview(b)
        }
        refresh()
    }
    required init?(coder: NSCoder) { fatalError() }

    @discardableResult
    func label(_ title: String, _ x: Int, _ y: Int, _ size: CGFloat) -> NSTextField {
        let label = NSTextField(labelWithString: title)
        label.font = .systemFont(ofSize: size, weight: .semibold)
        label.textColor = NSColor(red: 0.06, green: 0.26, blue: 0.21, alpha: 1)
        label.frame = NSRect(x: x, y: y, width: min(550, 825 - x), height: Int(size * 1.45))
        addSubview(label)
        return label
    }
    @objc func toggle(_ sender: NSButton) {
        if !watered.insert(sender.tag).inserted { watered.remove(sender.tag) }
        refresh()
    }
    func refresh() {
        count.stringValue = "\(watered.count) / 3"
        for b in buttons {
            let done = watered.contains(b.tag)
            b.title = done ? (zh ? "✓  已浇水" : "✓  Watered") : (zh ? "标记已浇水" : "Mark watered")
            b.contentTintColor = done ? .systemGreen : .labelColor
        }
    }
    func capture(_ file: URL) throws {
        layoutSubtreeIfNeeded()
        displayIfNeeded()
        let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 1720, pixelsHigh: 940,
            bitsPerSample: 8, samplesPerPixel: 4, hasAlpha: true, isPlanar: false,
            colorSpaceName: .deviceRGB, bytesPerRow: 0, bitsPerPixel: 0)!
        rep.size = bounds.size
        cacheDisplay(in: bounds, to: rep)
        try rep.representation(using: .png, properties: [:])!.write(to: file)
    }
}

let app = NSApplication.shared
app.appearance = NSAppearance(named: .aqua)
let window = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 860, height: 470),
                      styleMask: [.titled, .closable], backing: .buffered, defer: false)
if CommandLine.arguments.count == 3 && CommandLine.arguments[1] == "--capture" {
    let out = URL(fileURLWithPath: CommandLine.arguments[2])
    for lang in ["zh-Hans", "en-US"] {
        let garden = Garden(zh: lang == "zh-Hans")
        window.contentView = garden
        try garden.capture(out.appendingPathComponent("\(lang)-01.png"))
        garden.buttons[0].performClick(nil)
        precondition(garden.watered.count == 2)
        try garden.capture(out.appendingPathComponent("\(lang)-02.png"))
    }
} else {
    window.contentView = Garden(zh: Locale.preferredLanguages.first?.hasPrefix("zh") == true)
    window.center()
    window.makeKeyAndOrderFront(nil)
    app.setActivationPolicy(.regular)
    app.run()
}
