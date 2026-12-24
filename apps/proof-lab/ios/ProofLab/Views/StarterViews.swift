import DoughKit
import PhotosUI
import SwiftUI

enum StarterRoute: Hashable {
	case starter(UUID)
	case photo(starter: UUID, photo: UUID)
}

struct StartersView: View {
	@Environment(AppModel.self) private var model
	@Binding var path: [StarterRoute]
	@State private var name = ""

	var body: some View {
		ScrollView {
			TimelineView(.periodic(from: .now, by: 30)) { context in
				LazyVStack(spacing: 14) {
					if model.starters.isEmpty {
						EmptyStateView(
							title: "No starter yet",
							message: "Put a rubber band or a marker line at the top of your starter when you feed it. A photo later shows how far past it has climbed, and when it will be ready."
						)
					}
					ForEach(model.starters) { starter in
						NavigationLink(value: StarterRoute.starter(starter.id)) {
							StarterCard(starter: starter, now: context.date)
						}
						.buttonStyle(.plain)
					}
					Panel(title: model.starters.isEmpty ? "Add yours" : "Add another") {
						TextField("Name", text: $name).font(.monoBody).textFieldStyle(.roundedBorder)
						BlockButton(title: "Add starter", tint: Palette.hot) {
							path.append(.starter(model.addStarter(named: name)))
							name = ""
						}
					}
				}
				.padding(16)
			}
		}
		.background(Palette.paper)
		.navigationTitle("Starter")
		.navigationDestination(for: StarterRoute.self) { route in
			switch route {
			case .starter(let id): StarterView(starterID: id, path: $path)
			case .photo(let starter, let photo): JarPhotoView(starterID: starter, photoID: photo)
			}
		}
	}
}

extension StarterPhase {
	var tint: Color {
		switch self {
		case .ready: Palette.go
		case .needsPhoto, .sluggish: Palette.hot
		default: Palette.inkSoft
		}
	}
}

private func dayAndTime(_ date: Date) -> String {
	date.formatted(.dateTime.weekday(.abbreviated).hour().minute())
}

private func times(_ ratio: Double, places: Int = 1) -> String {
	Formatting.rounded(ratio, places: places) + "×"
}

private struct StarterCard: View {
	var starter: Starter
	var now: Date

	var body: some View {
		let state = starter.assess(at: now)
		Panel {
			HStack(spacing: 16) {
				JarGauge(state: state, readyRatio: starter.readyRatio).frame(width: 44, height: 66)
				VStack(alignment: .leading, spacing: 3) {
					Text(starter.name).font(.monoTitle).foregroundStyle(Palette.ink)
					Text(state?.phase.label ?? "Not fed yet")
						.font(.mono(14, .semibold))
						.foregroundStyle(state?.phase.tint ?? Palette.inkSoft)
					Text(timing(state)).font(.mono(11)).foregroundStyle(Palette.inkMute)
				}
				Spacer(minLength: 0)
				if starter.needsLook(at: now) { BadgePill(text: "Check") }
			}
		}
	}

	private func timing(_ state: StarterAssessment?) -> String {
		guard let state else { return "Feed it to start the clock" }
		if state.phase == .ready || state.phase == .pastPeak { return "Got there " + dayAndTime(state.readyAt) }
		guard state.readyAt > now else { return "Was due " + dayAndTime(state.readyAt) }
		return "Ready \(dayAndTime(state.readyAt)), in \(Formatting.hours(state.readyAt.timeIntervalSince(now) / 3600))"
	}
}

/// A small jar filled to the last measured height, with the band and the ready line marked.
private struct JarGauge: View {
	var state: StarterAssessment?
	var readyRatio: Double

	var body: some View {
		let ratio = state?.riseRatio ?? 1
		// Leaves room above the ready line for a starter that goes past it.
		let full = max(readyRatio * 1.25, ratio * 1.1)
		Canvas { context, size in
			func y(_ height: Double) -> CGFloat { size.height * CGFloat(1 - height / full) }
			func line(_ height: Double, _ color: Color, _ width: CGFloat) {
				context.fill(
					Path(CGRect(x: 0, y: y(height) - width / 2, width: size.width, height: width)),
					with: .color(color)
				)
			}
			if state != nil {
				context.fill(
					Path(CGRect(x: 0, y: y(ratio), width: size.width, height: size.height - y(ratio))),
					with: .color(Color(red: 0.89, green: 0.81, blue: 0.64))
				)
			}
			line(1, Palette.hot, 4)
			line(readyRatio, Palette.go, 1.5)
		}
		.clipShape(RoundedRectangle(cornerRadius: 8))
		.overlay(RoundedRectangle(cornerRadius: 8).strokeBorder(Palette.ink, lineWidth: 2))
		.accessibilityLabel("Starter at \(Formatting.rounded(ratio, places: 1)) times its fed height")
	}
}

struct StarterView: View {
	@Environment(AppModel.self) private var model
	@Environment(\.dismiss) private var dismiss
	let starterID: UUID
	@Binding var path: [StarterRoute]

	@State private var showingCamera = false
	@State private var picked: PhotosPickerItem?
	@State private var working = false
	@State private var failed = false
	@State private var confirmingDelete = false

	var body: some View {
		ScrollView {
			if let starter = model.starter(id: starterID) {
				TimelineView(.periodic(from: .now, by: 30)) { context in
					VStack(spacing: 14) {
						if let feeding = starter.current, let state = starter.assess(at: context.date) {
							status(starter, feeding, state, now: context.date)
							photoCheck(feeding)
						}
						FeedPanel(starter: starter)
						readyPanel(starter)
						BlockButton(title: "Delete starter", tint: Palette.hot, filled: false) { confirmingDelete = true }
					}
					.padding(16)
				}
			} else {
				EmptyStateView(title: "Gone", message: "This starter has been deleted.")
			}
		}
		.background(Palette.paper)
		.navigationTitle(model.starter(id: starterID)?.name ?? "Starter")
		.navigationBarTitleDisplayMode(.inline)
		.fullScreenCover(isPresented: $showingCamera) {
			CameraView { bringIn($0) }.ignoresSafeArea()
		}
		.onChange(of: picked) { _, item in
			guard let item else { return }
			picked = nil
			Task {
				if let data = try? await item.loadTransferable(type: Data.self) {
					bringIn(data)
				} else {
					failed = true
				}
			}
		}
		.confirmationDialog("Delete this starter and its photos?", isPresented: $confirmingDelete, titleVisibility: .visible) {
			Button("Delete", role: .destructive) {
				if let starter = model.starter(id: starterID) { model.deleteStarter(starter) }
				dismiss()
			}
		}
	}

	private func bringIn(_ data: Data) {
		working = true
		failed = false
		Task {
			let id = await model.addPhoto(data, to: starterID)
			working = false
			if let id {
				path.append(.photo(starter: starterID, photo: id))
			} else {
				failed = true
			}
		}
	}

	private func status(_ starter: Starter, _ feeding: Feeding, _ state: StarterAssessment, now: Date) -> some View {
		Panel(title: "Now", trailing: "Fed " + dayAndTime(feeding.fedAt)) {
			HStack(spacing: 20) {
				JarGauge(state: state, readyRatio: starter.readyRatio).frame(width: 84, height: 130)
				VStack(alignment: .leading, spacing: 6) {
					Text(state.phase.label).font(.monoTitle).foregroundStyle(state.phase.tint)
					Text(state.advice).font(.monoBody).foregroundStyle(Palette.inkSoft)
				}
			}
			Hairline()
			HStack(alignment: .top, spacing: 12) {
				StatTile(
					label: "Risen",
					value: state.riseRatio.map { times($0) } ?? "No photo",
					caption: "ready at " + times(starter.readyRatio)
				)
				StatTile(
					label: state.readyAt <= now ? "Was ready" : "Ready about",
					value: dayAndTime(state.readyAt),
					caption: state.fromPhoto ? "going by your photos" : "typical for this feed"
				)
			}
		}
	}

	private func photoCheck(_ feeding: Feeding) -> some View {
		Panel(title: "Photo check") {
			Text("Fill the frame with the jar and hold the phone level with the band.")
				.font(.mono(11))
				.foregroundStyle(Palette.inkMute)
			if CameraView.isAvailable {
				BlockButton(title: working ? "Reading photo" : "Take a photo", tint: Palette.hot) { showingCamera = true }
					.disabled(working)
			}
			PhotosPicker(selection: $picked, matching: .images) {
				Text("Choose from library")
					.font(.mono(13, .semibold))
					.textCase(.uppercase)
					.frame(maxWidth: .infinity)
					.padding(.vertical, 12)
					.foregroundStyle(Palette.ink)
					.overlay(Rectangle().strokeBorder(Palette.ink, lineWidth: 1))
			}
			.disabled(working)
			if failed {
				Text("That photo wouldn't open. Try another.").font(.mono(11)).foregroundStyle(Palette.hot)
			}
			if !feeding.photos.isEmpty {
				ScrollView(.horizontal, showsIndicators: false) {
					HStack(alignment: .top, spacing: 10) {
						ForEach(feeding.photos.sorted { $0.takenAt > $1.takenAt }) { photo in
							NavigationLink(value: StarterRoute.photo(starter: starterID, photo: photo.id)) {
								Thumbnail(photo: photo, fedAt: feeding.fedAt)
							}
							.buttonStyle(.plain)
						}
					}
				}
			}
		}
	}

	private func readyPanel(_ starter: Starter) -> some View {
		Panel(title: "When is it ready?") {
			Picker("Ready at", selection: Binding(
				get: { starter.readyRatio },
				set: { model.setReadyRatio($0, for: starter.id) }
			)) {
				Text("1.75×").tag(1.75)
				Text("Doubled").tag(2.0)
				Text("2.5×").tag(2.5)
				Text("Tripled").tag(3.0)
			}
			.pickerStyle(.segmented)
			if starter.feedings.count > 1, starter.pace != 1 {
				Text("Yours runs about \(Int(abs(starter.pace - 1) * 100)) % \(starter.pace > 1 ? "slower" : "faster") than typical, going by past photos.")
					.font(.mono(11))
					.foregroundStyle(Palette.inkMute)
			}
		}
	}
}

private struct FeedPanel: View {
	@Environment(AppModel.self) private var model
	var starter: Starter
	@State private var plan: Feeding

	init(starter: Starter) {
		self.starter = starter
		var plan = starter.current ?? Feeding(fedAt: .distantPast)
		plan.photos = []
		_plan = State(initialValue: plan)
	}

	var body: some View {
		let first = starter.current == nil
		Panel(title: first ? "First feed" : "Feed it again") {
			NumberField(label: "Starter", suffix: "g", value: $plan.starterGrams, range: 1...2000, decimals: 0)
			NumberField(label: "Flour", suffix: "g", value: $plan.flourGrams, range: 1...5000, decimals: 0)
			NumberField(label: "Water", suffix: "g", value: $plan.waterGrams, range: 0...5000, decimals: 0)
			NumberField(label: "Room", suffix: "°C", value: $plan.temperatureC, range: 5...38, decimals: 1)
			Text("Should take about \(Formatting.hours(plan.typicalHours * starter.pace)). Move the band to the new level once it's stirred in.")
				.font(.mono(11))
				.foregroundStyle(Palette.inkMute)
			BlockButton(title: "Fed just now", tint: first ? Palette.hot : Palette.ink, filled: first) {
				var feeding = plan
				feeding.id = UUID()
				feeding.fedAt = Date()
				model.feed(starter.id, feeding)
			}
		}
	}
}

private struct Thumbnail: View {
	@Environment(AppModel.self) private var model
	var photo: StarterPhoto
	var fedAt: Date
	@State private var image: UIImage?

	var body: some View {
		VStack(alignment: .leading, spacing: 3) {
			Palette.hairline
				.overlay { if let image { Image(uiImage: image).resizable().scaledToFill() } }
				.frame(width: 78, height: 104)
				.clipped()
			Text(photo.marks?.riseRatio.map { times($0) } ?? "Set lines").font(.mono(13, .semibold)).foregroundStyle(Palette.ink)
			Text("+" + Formatting.hours(photo.takenAt.timeIntervalSince(fedAt) / 3600))
				.font(.mono(11))
				.foregroundStyle(Palette.inkMute)
		}
		.task(id: photo.fileName) {
			image = await model.photos.load(photo.fileName)?.byPreparingThumbnail(ofSize: CGSize(width: 312, height: 416))
		}
	}
}

/// The photo with its three lines. They start where the app found them, and drag from anywhere near.
struct JarPhotoView: View {
	@Environment(AppModel.self) private var model
	@Environment(\.dismiss) private var dismiss
	let starterID: UUID
	let photoID: UUID

	@State private var marks: JarMarks?
	@State private var found = false
	@State private var image: UIImage?

	private var starter: Starter? { model.starter(id: starterID) }
	private var feeding: Feeding? { starter?.feedings.first { $0.photos.contains { $0.id == photoID } } }
	private var photo: StarterPhoto? { feeding?.photos.first { $0.id == photoID } }

	var body: some View {
		VStack(spacing: 14) {
			if let starter, let photo {
				Text(found ? "Drag any line that isn't quite right." : "Couldn't pick out the band. Drag the three lines into place.")
					.font(.monoBody)
					.frame(maxWidth: .infinity, alignment: .leading)
				if let image, let current = marks {
					Image(uiImage: image)
						.resizable()
						.scaledToFit()
						.overlay { JarLines(marks: Binding(get: { current }, set: { marks = $0 })) }
						.frame(maxHeight: .infinity)
				} else {
					Spacer()
				}
				if let marks {
					rise(marks, starter)
					BlockButton(title: "Save", tint: Palette.hot) {
						model.setMarks(marks, photoID: photoID, starterID: starterID)
						dismiss()
					}
					.disabled(marks.riseRatio == nil)
				}
				BlockButton(title: "Delete photo", tint: Palette.inkMute, filled: false) {
					model.deletePhoto(photo, starterID: starterID)
					dismiss()
				}
			} else {
				EmptyStateView(title: "Gone", message: "This photo has been deleted.")
			}
		}
		.padding(16)
		.background(Palette.paper)
		.navigationTitle("Jar photo")
		.navigationBarTitleDisplayMode(.inline)
		.task {
			guard marks == nil, let photo else { return }
			// With nothing found, the last photo's lines are the best guess: same jar, same shelf.
			let previous = feeding?.photos.filter { $0.id != photoID }.max { $0.takenAt < $1.takenAt }?.marks
			found = photo.marks != nil
			marks = photo.marks ?? previous ?? JarMarks(levelY: 0.45, bandY: 0.6, bottomY: 0.85)
			image = model.photos.load(photo.fileName)
		}
	}

	private func rise(_ marks: JarMarks, _ starter: Starter) -> some View {
		HStack(alignment: .firstTextBaseline, spacing: 12) {
			Text(marks.riseRatio.map { times($0, places: 2) } ?? "Check the lines").font(.monoTitle)
			Text(verdict(marks.riseRatio, starter.readyRatio)).font(.mono(11)).foregroundStyle(Palette.inkMute)
			Spacer(minLength: 0)
		}
	}

	private func verdict(_ ratio: Double?, _ ready: Double) -> String {
		guard let ratio else { return "The bottom line needs to sit below the band." }
		return ratio >= ready ? "Past your ready line of \(times(ready, places: 2))" : "You use it at \(times(ready, places: 2))"
	}
}

private struct JarLines: View {
	@Binding var marks: JarMarks
	@State private var held: WritableKeyPath<JarMarks, Double>?
	@State private var heldFrom = 0.0

	private struct Line {
		let label: String
		let tint: Color
		let key: WritableKeyPath<JarMarks, Double>
		let side: Alignment
	}

	/// How far a line is from the finger. Just after feeding the top and band lines coincide, and the
	/// top is the one that moves, so the band gives way.
	private func reach(_ key: WritableKeyPath<JarMarks, Double>, from y: Double) -> Double {
		abs(marks[keyPath: key] - y) + (key == \JarMarks.bandY ? 0.004 : 0)
	}

	/// One tag left, one right, one in the middle, so they stay readable when lines meet.
	private var lines: [Line] {
		[
			Line(label: "Top of starter", tint: Palette.go, key: \.levelY, side: .bottomLeading),
			Line(label: "Band", tint: Palette.hot, key: \.bandY, side: .bottomTrailing),
			Line(label: "Bottom of jar", tint: Palette.cold, key: \.bottomY, side: .bottom)
		]
	}

	var body: some View {
		GeometryReader { space in
			ZStack(alignment: .top) {
				Color.clear.contentShape(Rectangle())
				ForEach(lines, id: \.label) { line in
					Rectangle()
						.fill(line.tint)
						.frame(height: 2.5)
						.shadow(color: .black.opacity(0.5), radius: 1)
						.overlay(alignment: line.side) {
							Text(line.label)
								.font(.monoLabel)
								.fixedSize()
								.padding(.horizontal, 7)
								.padding(.vertical, 3)
								.foregroundStyle(.white)
								.background(line.tint)
						}
						.offset(y: CGFloat(marks[keyPath: line.key]) * space.size.height - 1.25)
						.accessibilityElement()
						.accessibilityLabel(line.label)
						.accessibilityAdjustableAction { direction in
							let step = direction == .increment ? -0.01 : 0.01
							marks[keyPath: line.key] = min(max(marks[keyPath: line.key] + step, 0), 1)
						}
				}
			}
			.gesture(
				DragGesture(minimumDistance: 1)
					.onChanged { drag in
						let height = Double(space.size.height)
						guard height > 0 else { return }
						if held == nil {
							let y = Double(drag.startLocation.y) / height
							held = lines.map(\.key).min { reach($0, from: y) < reach($1, from: y) }
							if let held { heldFrom = marks[keyPath: held] }
						}
						if let held {
							marks[keyPath: held] = min(max(heldFrom + Double(drag.translation.height) / height, 0), 1)
						}
					}
					.onEnded { _ in held = nil }
			)
		}
	}
}
