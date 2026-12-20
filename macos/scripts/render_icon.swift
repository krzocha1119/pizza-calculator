// Renders an SVG into a transparent PNG with the macOS icon-grid inset.
// Usage: swift scripts/render_icon.swift <in.svg> <out.png> <size>
import AppKit

let args = CommandLine.arguments
guard args.count == 4, let image = NSImage(contentsOfFile: args[1]), let size = Int(args[3]) else {
    FileHandle.standardError.write("usage: render_icon.swift in.svg out.png size\n".data(using: .utf8)!)
    exit(1)
}
let rep = NSBitmapImageRep(
    bitmapDataPlanes: nil, pixelsWide: size, pixelsHigh: size, bitsPerSample: 8,
    samplesPerPixel: 4, hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
    bytesPerRow: 0, bitsPerPixel: 0
)!
NSGraphicsContext.saveGraphicsState()
NSGraphicsContext.current = NSGraphicsContext(bitmapImageRep: rep)
let inset = CGFloat(size) * 100 / 1024  // Apple's grid: 824 px artwork in a 1024 px canvas
image.draw(in: NSRect(x: 0, y: 0, width: size, height: size).insetBy(dx: inset, dy: inset))
NSGraphicsContext.restoreGraphicsState()
try! rep.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: args[2]))
