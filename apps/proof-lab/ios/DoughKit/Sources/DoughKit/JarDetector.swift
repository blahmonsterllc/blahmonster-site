import Foundation

/// A small upright RGB picture of the jar: three bytes a pixel, row by row from the top.
public struct JarRaster: Sendable, Equatable {
	public let width: Int
	public let height: Int
	public let rgb: [UInt8]

	/// What the apps shrink a photo to before detection. Bigger only adds noise.
	public static let standardWidth = 48
	public static let standardHeight = 240

	public init?(width: Int, height: Int, rgb: [UInt8]) {
		guard width > 0, height > 0, rgb.count == width * height * 3 else { return nil }
		self.width = width
		self.height = height
		self.rgb = rgb
	}
}

/// Finds the rubber band (or marker line), the top of the starter and the bottom of the jar in a
/// photo of a jar standing upright in the middle of the frame.
///
/// It starts from the band, because a thin line that differs from what is both above and below it
/// is the most distinctive thing in the picture. Whatever sits just under the band has to be
/// starter, since the band marks where the starter was when it was fed. That gives a colour to
/// follow up to the top of the starter and down to the bottom of the jar.
///
/// It returns nil rather than guess when no line stands out. The apps show the lines for the baker
/// to correct either way, so this only has to save dragging, never to be trusted blindly.
public enum JarDetector {
	private static let minLineContrast = 14.0
	private static let minStarterTolerance = 9.0

	private struct Shade {
		var l = 0.0
		var b = 0.0
		var r = 0.0

		/// Colour counts for more than brightness, which glare and shadow change along the jar.
		func distance(to other: Shade) -> Double {
			let dl = 0.6 * (l - other.l)
			let db = 1.4 * (b - other.b)
			let dr = 1.4 * (r - other.r)
			return (dl * dl + db * db + dr * dr).squareRoot()
		}
	}

	private static func mean(_ rows: [Shade], _ from: Int, _ to: Int) -> Shade {
		let a = max(0, from)
		let z = min(rows.count, max(to, a + 1))
		var sum = Shade()
		for row in rows[a..<z] {
			sum.l += row.l
			sum.b += row.b
			sum.r += row.r
		}
		let n = Double(z - a)
		return Shade(l: sum.l / n, b: sum.b / n, r: sum.r / n)
	}

	/// One colour per row: the median of the middle of the picture, which ignores glare streaks.
	private static func rows(_ raster: JarRaster) -> [Shade] {
		let from = Int(Double(raster.width) * 0.34)
		let to = max(from + 1, Int(Double(raster.width) * 0.66))
		return (0..<raster.height).map { y in
			let median = (0..<3).map { channel -> Double in
				let values = (from..<to).map { raster.rgb[(y * raster.width + $0) * 3 + channel] }.sorted()
				return Double(values[values.count / 2])
			}
			let luma = 0.299 * median[0] + 0.587 * median[1] + 0.114 * median[2]
			return Shade(l: luma, b: 0.564 * (median[2] - luma), r: 0.713 * (median[0] - luma))
		}
	}

	public static func detect(_ raster: JarRaster) -> JarMarks? {
		let rows = rows(raster)
		let h = raster.height
		func part(_ fraction: Double) -> Int { max(1, Int((Double(h) * fraction).rounded())) }

		// 1. The line. A window straddling an ordinary edge is a blend of the two sides and lies
		// between them, so score only how far off that path the colour is.
		let gap = part(0.012)
		let side = part(0.035)
		var best = 0.0
		var bandTop = -1
		var bandBottom = -1
		for thickness in [part(0.008), part(0.015), part(0.025), part(0.04)] {
			let first = part(0.12)
			let last = part(0.92) - thickness
			guard first <= last else { continue }
			for top in first...last {
				let line = mean(rows, top, top + thickness)
				let above = mean(rows, top - gap - side, top - gap)
				let below = mean(rows, top + thickness + gap, top + thickness + gap + side)
				let score = (line.distance(to: above) + line.distance(to: below) - above.distance(to: below)) / 2
				if score > best {
					best = score
					bandTop = top
					bandBottom = top + thickness
				}
			}
		}
		guard best >= minLineContrast else { return nil }

		// 2. What starter looks like in this light, taken from just under the line.
		let sampleFrom = bandBottom + gap
		let sampleTo = min(h, sampleFrom + part(0.05))
		guard sampleTo - sampleFrom >= 2 else { return nil }
		let starter = mean(rows, sampleFrom, sampleTo)
		let spread = (sampleFrom..<sampleTo).reduce(0) { $0 + rows[$1].distance(to: starter) }
			/ Double(sampleTo - sampleFrom)

		// The row's colour averaged with its neighbours, to take the edge off grain.
		func difference(_ row: Int) -> Double { mean(rows, row - 1, row + 2).distance(to: starter) }

		// 3. Follow that colour each way, stepping over short interruptions such as big bubbles.
		let patience = part(0.02)
		func follow(from start: Int, step: Int) -> Int {
			// How different things get beyond the starter sets how strict to be about its edge.
			var furthest = 0.0
			var y = start
			while y >= 0, y < h {
				furthest = max(furthest, difference(y))
				y += step
			}
			let tolerance = max(min(max(minStarterTolerance, spread * 4), furthest * 0.5), furthest * 0.35)
			var edge = start
			var misses = 0
			y = start
			while y >= 0, y < h, misses <= patience {
				if difference(y) <= tolerance {
					edge = y + step
					misses = 0
				} else {
					misses += 1
				}
				y += step
			}
			return edge
		}

		let bandY = Double(bandTop + bandBottom) / 2
		let aboveBand = bandTop - gap - 1
		let top = follow(from: aboveBand, step: -1)
		// Nothing starter-coloured above the line means it hasn't risen past it yet.
		let level = abs(top - aboveBand) <= gap ? bandY : Double(top) + 1
		let bottom = Double(follow(from: sampleFrom, step: 1))
		guard bottom - bandY >= Double(h) * 0.05 else { return nil }

		return JarMarks(
			levelY: level / Double(h),
			bandY: bandY / Double(h),
			bottomY: min(bottom / Double(h), 1)
		)
	}
}
