#!/usr/bin/env swift
import AppKit
import CoreGraphics
import Foundation

guard CommandLine.arguments.count >= 4 else {
    fputs("Usage: badge_appicon.swift <iconset_dir> <badge_text> <hex_color>\n", stderr)
    exit(1)
}

let iconsetDir = URL(fileURLWithPath: CommandLine.arguments[1])
let badgeText = String(CommandLine.arguments[2].prefix(10)).uppercased()
let hexColor = CommandLine.arguments[3].trimmingCharacters(in: CharacterSet(charactersIn: "#"))

func parseColor(_ hex: String) -> NSColor {
    var rgb: UInt64 = 0
    Scanner(string: hex).scanHexInt64(&rgb)
    let r = CGFloat((rgb >> 16) & 0xFF) / 255.0
    let g = CGFloat((rgb >> 8) & 0xFF) / 255.0
    let b = CGFloat(rgb & 0xFF) / 255.0
    return NSColor(srgbRed: r, green: g, blue: b, alpha: 1.0)
}

let accent = parseColor(hexColor)
let fm = FileManager.default
guard let items = try? fm.contentsOfDirectory(at: iconsetDir, includingPropertiesForKeys: nil) else {
    fputs("Failed to list \(iconsetDir.path)\n", stderr)
    exit(1)
}

for url in items where url.pathExtension.lowercased() == "png" {
    guard let srcImg = NSImage(contentsOf: url),
          let tiff = srcImg.tiffRepresentation,
          let rep = NSBitmapImageRep(data: tiff) else { continue }
    let w = rep.pixelsWide
    let h = rep.pixelsHigh
    guard w > 0, h > 0 else { continue }

    guard let ctx = CGContext(
        data: nil,
        width: w,
        height: h,
        bitsPerComponent: 8,
        bytesPerRow: w * 4,
        space: CGColorSpaceCreateDeviceRGB(),
        bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue
    ) else { continue }

    if let cg = rep.cgImage {
        ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
    }

    let fw = CGFloat(w)
    let fh = CGFloat(h)
    let ribbonH = max(14.0, fh * 0.25)

    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.current = NSGraphicsContext(cgContext: ctx, flipped: false)

    accent.setFill()
    NSBezierPath(rect: CGRect(x: 0, y: 0, width: fw, height: ribbonH)).fill()

    let borderW = max(1.0, fw * 0.03)
    accent.withAlphaComponent(0.95).setStroke()
    let borderPath = NSBezierPath(rect: CGRect(x: borderW / 2, y: borderW / 2, width: fw - borderW, height: fh - borderW))
    borderPath.lineWidth = borderW
    borderPath.stroke()

    let fontSize = max(8.0, ribbonH * 0.54)
    let font = NSFont.systemFont(ofSize: fontSize, weight: .heavy)
    let style = NSMutableParagraphStyle()
    style.alignment = .center
    let attrs: [NSAttributedString.Key: Any] = [
        .font: font,
        .foregroundColor: NSColor.white,
        .paragraphStyle: style,
    ]
    let str = NSAttributedString(string: badgeText, attributes: attrs)
    let textRect = CGRect(x: fw * 0.04, y: (ribbonH - fontSize * 1.15) * 0.5, width: fw * 0.92, height: fontSize * 1.3)
    str.draw(in: textRect)

    NSGraphicsContext.restoreGraphicsState()

    if let outCG = ctx.makeImage() {
        let outRep = NSBitmapImageRep(cgImage: outCG)
        if let pngData = outRep.representation(using: .png, properties: [:]) {
            try? pngData.write(to: url)
        }
    }
}
