'use client';

import { useCallback, useEffect, useRef, useState } from 'react';

// Tap tempo, the thing TapClick does best. Tap a few times and the pendulum
// picks up your beat. Sound is off until asked for.

export default function TempoDemo() {
	const [bpm, setBpm] = useState(92);
	const [sound, setSound] = useState(false);
	const taps = useRef<number[]>([]);
	const arm = useRef<HTMLDivElement>(null);
	const box = useRef<HTMLDivElement>(null);
	const live = useRef({ bpm, sound });
	const audio = useRef<AudioContext | null>(null);
	const origin = useRef(0);
	live.current = { bpm, sound };

	const click = useCallback(() => {
		const ac = audio.current;
		if (!ac) return;
		const osc = ac.createOscillator();
		const gain = ac.createGain();
		osc.frequency.value = 1500;
		gain.gain.setValueAtTime(0.22, ac.currentTime);
		gain.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + 0.05);
		osc.connect(gain).connect(ac.destination);
		osc.start();
		osc.stop(ac.currentTime + 0.06);
	}, []);

	useEffect(() => {
		const el = box.current;
		if (!el) return;
		const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
		let frame = 0;
		let beat = -1;
		origin.current = performance.now();
		const step = (t: number) => {
			const beats = ((t - origin.current) / 60000) * live.current.bpm;
			// The arm reaches one side or the other on every beat.
			if (arm.current && !still) {
				arm.current.style.transform = `rotate(${(Math.cos(beats * Math.PI) * 24).toFixed(2)}deg)`;
			}
			const n = Math.floor(beats);
			if (n !== beat) {
				beat = n;
				if (live.current.sound) click();
				el.classList.remove('is-beat');
				void el.offsetWidth;
				el.classList.add('is-beat');
			}
			frame = requestAnimationFrame(step);
		};
		const io = new IntersectionObserver(([e]) => {
			cancelAnimationFrame(frame);
			if (e.isIntersecting) frame = requestAnimationFrame(step);
		});
		io.observe(el);
		return () => {
			io.disconnect();
			cancelAnimationFrame(frame);
			void audio.current?.close();
			audio.current = null;
		};
	}, [click]);

	const tap = () => {
		const t = performance.now();
		const list = taps.current;
		if (list.length && t - list[list.length - 1] > 2000) list.length = 0;
		list.push(t);
		if (list.length > 6) list.shift();
		origin.current = t;
		if (list.length > 1) {
			const gap = (t - list[0]) / (list.length - 1);
			setBpm(Math.min(260, Math.max(30, Math.round(60000 / gap))));
		}
	};

	const toggleSound = () => {
		if (!audio.current) audio.current = new AudioContext();
		void audio.current.resume();
		setSound((s) => !s);
	};

	return (
		<div className="tempo" ref={box}>
			<div className="tempo-arm" ref={arm} aria-hidden="true">
				<i />
			</div>
			<button type="button" className="tempo-tap" onClick={tap}>
				<b>{bpm}</b>
				<span>Tap a tempo</span>
			</button>
			<button type="button" className="tempo-sound" aria-pressed={sound} onClick={toggleSound}>
				{sound ? 'Turn sound off' : 'Turn sound on'}
			</button>
		</div>
	);
}
