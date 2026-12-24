import DoughKit
import SwiftUI
import UIKit

/// Jar photos: a smaller, upright copy of each, kept beside the app's other files.
struct StarterPhotos: Sendable {
	struct Imported: Sendable {
		let fileName: String
		let marks: JarMarks?
	}

	let folder: URL
	private static let maxSide: CGFloat = 1600

	func url(_ name: String) -> URL { folder.appendingPathComponent(name) }

	func load(_ name: String) -> UIImage? { UIImage(contentsOfFile: url(name).path) }

	func delete(_ name: String) { try? FileManager.default.removeItem(at: url(name)) }

	/// Saves the photo and looks for the lines on it. Nil when the data isn't a picture.
	func importPhoto(_ data: Data) -> Imported? {
		guard let original = UIImage(data: data), original.size.width > 0, original.size.height > 0 else { return nil }
		let scale = min(1, Self.maxSide / max(original.size.width, original.size.height))
		// Redrawing also turns it upright: cameras store it sideways with a note saying how to turn it.
		let upright = Self.draw(original, CGSize(width: original.size.width * scale, height: original.size.height * scale))
		guard let jpeg = upright.jpegData(compressionQuality: 0.88) else { return nil }

		let name = UUID().uuidString + ".jpg"
		do {
			try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
			try jpeg.write(to: url(name), options: .atomic)
		} catch {
			return nil
		}
		return Imported(fileName: name, marks: Self.raster(upright).flatMap(JarDetector.detect))
	}

	private static func draw(_ image: UIImage, _ size: CGSize) -> UIImage {
		let format = UIGraphicsImageRendererFormat()
		format.scale = 1
		format.opaque = true
		let whole = CGSize(width: max(1, size.width.rounded()), height: max(1, size.height.rounded()))
		return UIGraphicsImageRenderer(size: whole, format: format).image { _ in
			image.draw(in: CGRect(origin: .zero, size: whole))
		}
	}

	/// Shrinks a photo to what the line finder works on.
	private static func raster(_ photo: UIImage) -> JarRaster? {
		let width = JarRaster.standardWidth
		let height = JarRaster.standardHeight
		// Halve first, so thin lines are averaged in rather than skipped over.
		var small = photo
		while small.size.width >= CGFloat(width * 2), small.size.height >= CGFloat(height * 2) {
			small = draw(small, CGSize(width: small.size.width / 2, height: small.size.height / 2))
		}
		guard let image = small.cgImage, let space = CGColorSpace(name: CGColorSpace.sRGB) else { return nil }

		var pixels = [UInt8](repeating: 0, count: width * height * 4)
		let drawn = pixels.withUnsafeMutableBytes { buffer -> Bool in
			guard let context = CGContext(
				data: buffer.baseAddress, width: width, height: height, bitsPerComponent: 8, bytesPerRow: width * 4,
				space: space, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue
			) else { return false }
			context.interpolationQuality = .high
			context.draw(image, in: CGRect(x: 0, y: 0, width: width, height: height))
			return true
		}
		guard drawn else { return nil }

		var rgb: [UInt8] = []
		rgb.reserveCapacity(width * height * 3)
		for index in stride(from: 0, to: pixels.count, by: 4) {
			rgb.append(contentsOf: pixels[index..<(index + 3)])
		}
		return JarRaster(width: width, height: height, rgb: rgb)
	}
}

/// The system camera. SwiftUI has no camera of its own.
struct CameraView: UIViewControllerRepresentable {
	var onPhoto: (Data) -> Void
	@Environment(\.dismiss) private var dismiss

	static var isAvailable: Bool { UIImagePickerController.isSourceTypeAvailable(.camera) }

	func makeUIViewController(context: Context) -> UIImagePickerController {
		let picker = UIImagePickerController()
		picker.sourceType = .camera
		picker.delegate = context.coordinator
		return picker
	}

	func updateUIViewController(_ controller: UIImagePickerController, context: Context) {}

	func makeCoordinator() -> Coordinator { Coordinator(self) }

	@MainActor
	final class Coordinator: NSObject, UIImagePickerControllerDelegate, UINavigationControllerDelegate {
		private let view: CameraView

		init(_ view: CameraView) { self.view = view }

		func imagePickerController(
			_ picker: UIImagePickerController,
			didFinishPickingMediaWithInfo info: [UIImagePickerController.InfoKey: Any]
		) {
			let image = info[.originalImage] as? UIImage
			if let data = image?.jpegData(compressionQuality: 0.95) { view.onPhoto(data) }
			view.dismiss()
		}

		func imagePickerControllerDidCancel(_ picker: UIImagePickerController) { view.dismiss() }
	}
}
