// Text recognition for scans, offline, on any Mac:  swift ocr.swift image.png [language ...]
// Languages are codes such as es-ES, en-US, fr-FR, hi-IN. Good on print, unreliable on old handwriting.
import AppKit
import Vision

let args = CommandLine.arguments
guard args.count > 1, let image = NSImage(contentsOfFile: args[1]),
      let cg = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
    print("usage: swift ocr.swift image.png [language ...]")
    exit(1)
}
let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.usesLanguageCorrection = false  // correction rewrites unusual surnames
if args.count > 2 { request.recognitionLanguages = Array(args[2...]) }
do { try VNImageRequestHandler(cgImage: cg).perform([request]) } catch { print("error: \(error)"); exit(1) }
for line in request.results ?? [] {
    guard let best = line.topCandidates(1).first else { continue }
    print(String(format: "%.2f  %@", best.confidence, best.string))
}
